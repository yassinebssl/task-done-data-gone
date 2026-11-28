import asyncio
import json

import httpx
import pytest

from auditlab.live import llm

KEYS = {"GEMINI_API_KEY": "gem-SECRET-1", "GROQ_API_KEY": "gsk-SECRET-2", "OPENROUTER_API_KEY": "sk-or-SECRET-3"}
MSG = [{"role": "user", "content": "hi"}]


def ok(text="hello", tool=None):
    m = {"role": "assistant", "content": text}
    if tool:
        m["tool_calls"] = [{"id": "c1", "type": "function", "function": {"name": tool, "arguments": "{}"}}]
    return httpx.Response(200, json={"choices": [{"message": m}]})


def brain(handler, env=KEYS, **kw):
    seen = []

    def wrapped(request):
        seen.append(request.url.host)
        return handler(request)
    b = llm.Brain(transport=httpx.MockTransport(wrapped), env=env, **kw)
    return b, seen


def run(coro):
    return asyncio.run(coro)


def test_first_provider_answers():
    b, seen = brain(lambda r: ok())
    c = run(b.complete(MSG, []))
    assert c.provider == "gemini" and c.model == "gemini-3.8-flash" and c.message["content"] == "hello"
    assert seen == ["generativelanguage.googleapis.com"] and c.latency_ms >= 0


def test_falls_back_on_429_5xx_and_timeout():
    def handler(r):
        if r.url.host.startswith("generativelanguage"):
            return httpx.Response(429, json={"error": {"message": "slow down"}})
        if r.url.host == "api.groq.com":
            return httpx.Response(503, text="down")
        return ok("from openrouter")
    b, seen = brain(handler)
    c = run(b.complete(MSG, []))
    assert c.provider == "openrouter" and [a.provider for a in c.attempts] == ["gemini", "gemini-lite", "groq", "openrouter"]
    assert [a.outcome for a in c.attempts] == ["429", "429", "5xx", "ok"]


def test_slow_provider_times_out_and_falls_back():
    async def handler(r):
        if r.url.host.startswith("generativelanguage"):
            await asyncio.sleep(2)
        return ok("fast")
    b = llm.Brain(transport=httpx.MockTransport(handler), env=KEYS, timeout_s=0.05)
    c = run(b.complete(MSG, []))
    assert c.provider == "groq" and c.attempts[0].outcome == "timeout"


def test_skips_provider_without_key():
    env = {k: v for k, v in KEYS.items() if k != "GEMINI_API_KEY"}
    b, seen = brain(lambda r: ok(), env=env)
    c = run(b.complete(MSG, []))
    assert c.provider == "groq" and "generativelanguage.googleapis.com" not in seen
    assert c.attempts[0].outcome == "no key"


def test_all_fail_raises_provider_unavailable_with_attempts():
    b, _ = brain(lambda r: httpx.Response(500, text="x"))
    with pytest.raises(llm.ProviderUnavailable) as e:
        run(b.complete(MSG, []))
    assert len(e.value.attempts) == 4


def test_key_never_in_error_or_repr():
    b, _ = brain(lambda r: httpx.Response(401, json={"error": {"message": "bad key gem-SECRET-1"}}))
    with pytest.raises(llm.ProviderUnavailable) as e:
        run(b.complete(MSG, []))
    blob = repr(b) + str(e.value) + json.dumps([a.__dict__ for a in e.value.attempts])
    assert not any(v in blob for v in KEYS.values())


def test_only_pins_one_provider():
    b, seen = brain(lambda r: httpx.Response(500, text="x"), only="groq")
    with pytest.raises(llm.ProviderUnavailable):
        run(b.complete(MSG, []))
    assert set(seen) == {"api.groq.com"}


def test_tools_sent_and_tool_call_returned():
    sent = {}

    def handler(r):
        sent.update(json.loads(r.content))
        return ok("", tool="read_inbox")
    b, _ = brain(handler)
    c = run(b.complete(MSG, [{"type": "function", "function": {"name": "read_inbox"}}]))
    assert sent["tools"] and sent["model"] == "gemini-3.8-flash"
    assert c.message["tool_calls"][0]["function"]["name"] == "read_inbox"


def test_describe_names_provider_and_model():
    b, _ = brain(lambda r: ok())
    assert b.describe() == "gemini / gemini-3.8-flash"
    assert llm.Brain(env=KEYS, only="groq").describe() == "groq / openai/gpt-oss-120b"


def test_empty_choices_counts_as_failure_and_falls_back():
    def handler(r):
        return httpx.Response(200, json={"choices": []}) if "generativelanguage" in r.url.host else ok("later")
    b, _ = brain(handler)
    c = run(b.complete(MSG, []))
    assert c.provider == "groq" and c.attempts[0].outcome == "empty reply"


def test_httpx_timeout_exception_is_labelled_timeout():
    def handler(r):
        if "generativelanguage" in r.url.host:
            raise httpx.ReadTimeout("slow")
        return ok("fine")
    b, _ = brain(handler)
    c = run(b.complete(MSG, []))
    assert c.provider == "groq" and c.attempts[0].outcome == "timeout"
