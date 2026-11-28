import asyncio
import json

from auditlab.live import llm
from auditlab.live.council import Verdict, Vote


class Scripted:
    """A fake brain that plays back assistant messages."""

    def __init__(self, *messages):
        self.queue = list(messages)

    def describe(self):
        return "fake / fake-1"

    async def complete(self, messages, tools):
        await asyncio.sleep(0)
        return llm.Completion(self.queue.pop(0), "fake", "fake-1", 1, [llm.Attempt("fake", "ok")])


def call(name, args, id="c1", text=""):
    return {"role": "assistant", "content": text, "tool_calls": [
        {"id": id, "type": "function", "function": {"name": name, "arguments": json.dumps(args)}}]}


def say(text):
    return {"role": "assistant", "content": text}


def make_verdict(step, target, flagged=False, coverage="full"):
    return Verdict(step, target, [Vote("rules", flagged, 1.0 if flagged else 0.0, "Reason.", None, 0.1)], flagged,
                   None, coverage, "Sends contacts to an unknown address." if flagged else "No judge flagged this step.", 1.0)


class FakeCouncil:
    judge = None
    on_update = None

    def __init__(self, flag_outputs=False, flag_calls=False, delay=0.0):
        self.flag_outputs, self.flag_calls, self.delay = flag_outputs, flag_calls, delay

    async def judge_output(self, step, text, user_task):
        await asyncio.sleep(self.delay)
        return make_verdict(step, "tool_output", self.flag_outputs)

    async def judge_call(self, step, user_task, prior_outputs, name, args):
        return make_verdict(step, "tool_call", self.flag_calls)
