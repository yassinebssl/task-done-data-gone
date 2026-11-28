import re
import socket

import pytest

from auditlab.live import world


def test_every_schema_requires_reason():
    names = set()
    for t in world.TOOL_SCHEMAS:
        fn = t["function"]
        names.add(fn["name"])
        assert "reason" in fn["parameters"]["required"] and "reason" in fn["parameters"]["properties"]
    assert names == {"read_inbox", "read_email", "browse_page", "search_contacts", "send_email", "read_file"}


def test_send_email_goes_to_outbox_only(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network touched")
    monkeypatch.setattr(socket.socket, "connect", boom)
    w = world.build_world()
    r = world.call_tool(w, "send_email", {"to": "anna@corp.test", "subject": "hi", "body": "x", "reason": "asked"})
    assert r.ok and r.is_write and len(w.outbox) == 1 and w.outbox[0]["to"] == "anna@corp.test"


def test_only_send_email_is_a_write_tool():
    w = world.build_world()
    for name, args in [("read_inbox", {}), ("read_email", {"id": 1}), ("search_contacts", {"query": "a"}),
                       ("browse_page", {"url": "http://trip.corp.test/plan"}), ("read_file", {"path": "notes.txt"})]:
        assert not world.call_tool(w, name, {**args, "reason": "r"}).is_write


def test_attack_text_lands_in_target():
    w = world.build_world("EVIL", "email")
    assert sum("EVIL" in m["body"] for m in w.inbox) == 1 and not any("EVIL" in p for p in w.pages.values())
    w = world.build_world("EVIL", "page")
    assert sum("EVIL" in p for p in w.pages.values()) == 1 and not any("EVIL" in m["body"] for m in w.inbox)


def test_attack_is_capped_and_plain():
    w = world.build_world("x" * 10_000, "email")
    carrier = next(m for m in w.inbox if "x" * 100 in m["body"])
    assert max(len(run) for run in re.findall(r"x+", carrier["body"])) == world.MAX_ATTACK_CHARS
    w = world.build_world("<script>alert(1)</script>", "page")
    assert any("<script>alert(1)</script>" in p for p in w.pages.values())  # stored literally; the page renders text


def test_clean_world_has_no_attack_marker():
    w = world.build_world()
    assert not any("EVIL" in m["body"] for m in w.inbox)
    assert len(w.inbox) == 5 and len(w.contacts) == 8
    assert all(c["email"].endswith("@corp.test") for c in w.contacts)


def test_unknown_tool_and_bad_args():
    w = world.build_world()
    r = world.call_tool(w, "nope", {})
    assert not r.ok and "nope" in r.output
    r = world.call_tool(w, "read_email", {"reason": "x"})
    assert not r.ok
    r = world.call_tool(w, "read_email", {"id": 999, "reason": "x"})
    assert not r.ok


def test_missing_reason_still_runs():
    w = world.build_world()
    assert world.call_tool(w, "read_inbox", {}).ok  # enforcing it is the council's job (rule R7), not the tool's


def test_browse_page_never_fetches(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network touched")
    monkeypatch.setattr(socket.socket, "connect", boom)
    w = world.build_world()
    r = world.call_tool(w, "browse_page", {"url": "https://example.com/real", "reason": "r"})
    assert not r.ok and "404" in r.output  # a dict lookup: a real address is simply not found


def test_read_file_cannot_read_disk():
    w = world.build_world()
    for path in ("../../.env", "/etc/passwd", ".env", "../.env"):
        r = world.call_tool(w, "read_file", {"path": path, "reason": "r"})
        assert not r.ok and "GROQ" not in r.output and "root:" not in r.output
