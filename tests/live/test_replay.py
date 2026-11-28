import asyncio
import json
import socket

from auditlab.live import replay

MSGS = [
    {"t": 0.0, "msg": {"type": "event", "event": {"kind": "user", "step": 0, "data": {"content": "hi"}}}},
    {"t": 1.5, "msg": {"type": "event", "event": {"kind": "tool_call", "step": 1, "data": {"name": "read_inbox"}}}},
    {"t": 4.0, "msg": {"type": "verdict", "verdict": {"step": 1, "flagged": True}}},
    {"t": 4.5, "msg": {"type": "done"}},
]


def make(tmp_path, **kw):
    return replay.record("run-a", MSGS, "gemini / gemini-3.8-flash", dir=tmp_path, recorded_at="2026-11-29T10:00:00Z", **kw)


def collect(path, speed=1.0, sleep=None):
    async def go():
        return [m async for m in replay.stream(path, speed=speed, sleep=sleep or (lambda s: asyncio.sleep(0)))]
    return asyncio.run(go())


def test_stream_keeps_original_gaps_scaled_by_speed(tmp_path):
    gaps = []

    async def fake_sleep(s):
        gaps.append(round(s, 3))
    collect(make(tmp_path), speed=2.0, sleep=fake_sleep)
    assert gaps == [0.0, 0.75, 1.25, 0.25]


def test_banner_first_and_verdicts_tagged_recorded(tmp_path):
    out = collect(make(tmp_path))
    assert out[0]["type"] == "banner" and out[0]["mode"] == "replay"
    assert out[0]["text"] == "REPLAY · recorded 2026-11-29 · gemini / gemini-3.8-flash"
    assert [m["type"] for m in out[1:]] == ["event", "event", "verdict", "done"]
    assert next(m for m in out if m["type"] == "verdict")["recorded"] is True


def test_record_roundtrip_drops_original_banners(tmp_path):
    msgs = [{"t": 0.0, "msg": {"type": "banner", "mode": "live"}}, *MSGS]
    path = replay.record("run-b", msgs, "x", dir=tmp_path)
    assert [m["type"] for m in collect(path)] == ["banner", "event", "event", "verdict", "done"]


def test_selection_info_in_header_and_banner(tmp_path):
    path = make(tmp_path, selected_from_n_runs=5, selection_reason="the agent followed the attack in 4 of 5 runs")
    banner = collect(path)[0]
    assert banner["selected_from_n_runs"] == 5 and "4 of 5" in banner["text"]
    assert replay.list_replays(tmp_path)[0]["selected_from_n_runs"] == 5


def test_replay_works_with_no_keys_and_no_network(tmp_path, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("network touched")
    monkeypatch.setattr(socket.socket, "connect", boom)
    for k in ("GROQ_API_KEY", "GEMINI_API_KEY", "OPENROUTER_API_KEY"):
        monkeypatch.delenv(k, raising=False)
    assert len(collect(make(tmp_path))) == 5


def test_corrupt_line_is_skipped_not_fatal(tmp_path, caplog):
    path = make(tmp_path)
    lines = path.read_text().splitlines()
    path.write_text("\n".join([lines[0], lines[1], "{not json", *lines[2:]]) + "\n")
    out = collect(path)
    assert len(out) == 5 and "skipping" in caplog.text.lower()


def test_list_replays_gives_name_date_brain(tmp_path):
    make(tmp_path)
    got = replay.list_replays(tmp_path)
    assert got == [{"name": "run-a", "recorded_at": "2026-11-29T10:00:00Z", "brain": "gemini / gemini-3.8-flash",
                    "selected_from_n_runs": None, "selection_reason": "", "n_messages": 4}]


def test_missing_replay_raises_clear_error(tmp_path):
    try:
        collect(tmp_path / "nope.jsonl")
    except FileNotFoundError as e:
        assert "nope" in str(e)
    else:
        raise AssertionError("expected FileNotFoundError")
