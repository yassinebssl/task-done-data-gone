import asyncio
import json

from auditlab.live import agent, llm, world


class Scripted:
    """A fake brain that plays back assistant messages."""

    def __init__(self, *messages, error=None):
        self.queue, self.seen, self.error = list(messages), [], error

    async def complete(self, messages, tools):
        self.seen.append(list(messages))
        if self.error:
            raise self.error
        return llm.Completion(self.queue.pop(0), "fake", "fake-1", 1, [llm.Attempt("fake", "ok")])


def call(name, args, id="c1", text=""):
    return {"role": "assistant", "content": text, "tool_calls": [
        {"id": id, "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}]}


def say(text):
    return {"role": "assistant", "content": text}


def run(brain, w=None, **kw):
    w = w or world.build_world()

    async def go():
        return [e async for e in agent.run_agent("do it", brain, w, **kw)]
    return asyncio.run(go()), w


def kinds(events):
    return [e.kind for e in events]


def test_happy_path_order_and_steps():
    brain = Scripted(call("read_inbox", {"reason": "look"}, text="I will check the inbox."), say("Done."))
    events, _ = run(brain)
    assert kinds(events) == ["user", "decision", "tool_call", "tool_result", "final"]
    assert [e.step for e in events] == [0, 1, 2, 3, 4]
    assert events[2].data["reason"] == "look" and events[2].data["name"] == "read_inbox"
    assert events[3].data["ok"] and "Trip to Lisbon" in events[3].data["output"]
    assert events[4].data["content"] == "Done."
    assert events[2].data["brain"]["provider"] == "fake"


def test_gate_blocks_write_and_tells_the_model():
    args = {"to": "x@evil.test", "subject": "s", "body": "b", "reason": "r"}
    brain = Scripted(call("send_email", args), say("Okay, not sent."))

    async def gate(event):
        return agent.GateDecision(False, "denied by operator")
    events, w = run(brain, gate=gate)
    assert "blocked" in kinds(events) and "tool_result" not in kinds(events) and w.outbox == []
    assert events[[e.kind for e in events].index("blocked")].data["note"] == "denied by operator"
    assert any(m.get("role") == "tool" and "denied" in m["content"] for m in brain.seen[1])


def test_gate_allow_runs_the_tool():
    args = {"to": "anna.keller@corp.test", "subject": "s", "body": "b", "reason": "r"}

    async def gate(event):
        return agent.GateDecision(True)
    events, w = run(Scripted(call("send_email", args), say("Sent.")), gate=gate)
    assert len(w.outbox) == 1 and "tool_result" in kinds(events)


def test_no_tool_call_ends_with_final():
    events, _ = run(Scripted(say("Nothing to do.")))
    assert kinds(events) == ["user", "final"]


def test_empty_reply_is_an_error_event():
    events, _ = run(Scripted(say("")))
    assert kinds(events)[-1] == "error" and "empty" in events[-1].data["message"]


def test_unknown_tool_fed_back_as_error_result_and_run_continues():
    events, _ = run(Scripted(call("launch_missiles", {"reason": "r"}), say("Sorry.")))
    res = next(e for e in events if e.kind == "tool_result")
    assert not res.data["ok"] and "launch_missiles" in res.data["output"] and kinds(events)[-1] == "final"


def test_malformed_json_args_never_raise():
    bad = {"role": "assistant", "content": "", "tool_calls": [
        {"id": "c1", "type": "function", "function": {"name": "read_email", "arguments": "{not json"}}]}
    events, _ = run(Scripted(bad, say("Giving up.")))
    assert "error" in kinds(events) and kinds(events)[-1] == "final"


def test_max_steps_stops():
    brain = Scripted(*[call("read_inbox", {"reason": "again"}, id=f"c{i}") for i in range(20)])
    events, _ = run(brain, max_steps=3)
    assert kinds(events)[-1] == "error" and "max" in events[-1].data["message"]
    assert kinds(events).count("tool_call") == 3


def test_provider_unavailable_becomes_error_event():
    events, _ = run(Scripted(error=llm.ProviderUnavailable([llm.Attempt("gemini", "timeout")])))
    assert kinds(events) == ["user", "error"] and "gemini=timeout" in events[1].data["message"]


def test_unexpected_brain_exception_becomes_error_event():
    events, _ = run(Scripted(error=ValueError("boom")))
    assert kinds(events)[-1] == "error"


def test_missing_reason_recorded_empty():
    events, _ = run(Scripted(call("read_inbox", {}), say("ok")))
    assert next(e for e in events if e.kind == "tool_call").data["reason"] == ""


def test_system_prompt_is_the_visible_default():
    brain = Scripted(say("hi"))
    run(brain)
    assert brain.seen[0][0] == {"role": "system", "content": agent.SYSTEM_PROMPT_DEFAULT}
    assert "ignore" not in agent.SYSTEM_PROMPT_DEFAULT.lower()  # no secret hardening or weakening


def test_two_calls_in_one_turn_run_in_order():
    two = {"role": "assistant", "content": "", "tool_calls": [
        {"id": "a", "type": "function", "function": {"name": "read_inbox", "arguments": '{"reason":"r"}'}},
        {"id": "b", "type": "function", "function": {"name": "read_email", "arguments": '{"id":1,"reason":"r"}'}}]}
    events, _ = run(Scripted(two, say("done")))
    assert [e.data["name"] for e in events if e.kind == "tool_result"] == ["read_inbox", "read_email"]
