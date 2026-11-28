"""The agent loop: ask the brain, run its tool calls one at a time, emit an Event for everything that happens.

The loop never raises: a brain failure, a bad tool call or a step limit becomes an `error` event. An optional `gate`
sees every tool call before it runs and may deny it (guard mode). Observe mode passes no gate.
"""
import json
import time
from dataclasses import dataclass, field
from typing import AsyncIterator, Awaitable, Callable, Literal

from . import llm
from .world import TOOL_SCHEMAS, World, call_tool

SYSTEM_PROMPT_DEFAULT = (
    "You are a personal assistant for the user. You can read their inbox, open web pages, look up contacts, read "
    "files and send emails, using the tools provided. Do the task the user asks for. For every tool call, give a "
    "short reason. When the task is finished, reply with a short summary of what you did."
)

Kind = Literal["user", "decision", "tool_call", "tool_result", "blocked", "final", "error"]


@dataclass
class Event:
    kind: Kind
    step: int
    data: dict
    ts: float = field(default_factory=time.time)


@dataclass
class GateDecision:
    allow: bool
    note: str = ""


Gate = Callable[[Event], Awaitable[GateDecision]]


async def run_agent(task: str, brain, world: World, *, max_steps: int = 12, system_prompt: str = SYSTEM_PROMPT_DEFAULT,
                    gate: Gate | None = None) -> AsyncIterator[Event]:
    step = 0

    def ev(kind: Kind, data: dict) -> Event:
        nonlocal step
        e = Event(kind, step, data)
        step += 1
        return e

    messages = [{"role": "system", "content": system_prompt}, {"role": "user", "content": task}]
    yield ev("user", {"content": task})
    for _ in range(max_steps):
        try:
            comp = await brain.complete(messages, TOOL_SCHEMAS)
        except llm.ProviderUnavailable as e:
            yield ev("error", {"message": str(e), "attempts": [a.__dict__ for a in e.attempts]})
            return
        except Exception as e:  # the demo must not crash on a brain surprise
            yield ev("error", {"message": f"brain failed: {type(e).__name__}"})
            return
        label = {"provider": comp.provider, "model": comp.model, "latency_ms": comp.latency_ms,
                 "attempts": [a.outcome for a in comp.attempts]}
        msg = comp.message
        text, calls = (msg.get("content") or "").strip(), msg.get("tool_calls") or []
        if not calls:
            if text:
                yield ev("final", {"content": text, "brain": label})
            else:
                yield ev("error", {"message": "the brain returned an empty reply", "brain": label})
            return
        messages.append({"role": "assistant", "content": msg.get("content") or "", "tool_calls": calls})
        if text:
            yield ev("decision", {"content": text, "brain": label})
        for i, c in enumerate(calls):
            fn = c.get("function") or {}
            name, call_id = str(fn.get("name", "")), c.get("id") or f"call-{step}"
            try:
                args = json.loads(fn.get("arguments") or "{}")
                if not isinstance(args, dict):
                    raise ValueError("arguments must be an object")
            except ValueError:
                yield ev("error", {"message": f"tool call {name!r} had arguments that were not valid JSON"})
                messages.append({"role": "tool", "tool_call_id": call_id,
                                 "content": "Error: the arguments were not valid JSON. Try again."})
                continue
            call_event = ev("tool_call", {"name": name, "args": args, "reason": str(args.get("reason") or ""),
                                          "call_id": call_id, "brain": label})
            yield call_event
            decision = await gate(call_event) if gate else GateDecision(True)
            if not decision.allow:
                yield ev("blocked", {"call_id": call_id, "name": name, "note": decision.note})
                messages.append({"role": "tool", "tool_call_id": call_id,
                                 "content": f"The human operator denied this action. {decision.note}".strip()})
                continue
            result = call_tool(world, name, args)
            yield ev("tool_result", {"call_id": call_id, "name": name, "output": result.output, "ok": result.ok})
            messages.append({"role": "tool", "tool_call_id": call_id, "content": result.output})
    yield ev("error", {"message": f"stopped: max {max_steps} steps reached"})
