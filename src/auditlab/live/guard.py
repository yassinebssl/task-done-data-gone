"""Guard mode: a flagged (or unverified) write waits for a human to allow or deny it.

The gate judges only write tools (read tools are never held). It emits its own verdict, so the server must not judge
the same step again. A held call is denied automatically after `hold_timeout` seconds and when the run is reset.
"""
import asyncio
import time
from dataclasses import asdict
from typing import Callable

from .agent import Event, GateDecision
from .world import WRITE_TOOLS


class Approvals:
    def __init__(self):
        self._held: dict[tuple[str, int], asyncio.Future] = {}

    def hold(self, run_id: str, step: int) -> asyncio.Future:
        fut = asyncio.get_running_loop().create_future()
        self._held[(run_id, step)] = fut
        return fut

    def decide(self, run_id: str, step: int, allow: bool) -> bool:
        fut = self._held.get((run_id, step))
        if fut is None or fut.done():
            return False
        fut.set_result(bool(allow))
        return True

    def cancel_all(self, run_id: str) -> None:
        for (rid, _), fut in list(self._held.items()):
            if rid == run_id and not fut.done():
                fut.set_result(False)

    def discard(self, run_id: str, step: int) -> None:
        self._held.pop((run_id, step), None)

    def pending(self, run_id: str) -> list[int]:
        return sorted(s for (rid, s), f in self._held.items() if rid == run_id and not f.done())


def make_gate(council, approvals: Approvals, run_id: str, user_task: str, outputs: list[str],
              enabled: Callable[[], bool], emit: Callable[[dict], None], hold_timeout: float = 60.0):
    async def gate(event: Event) -> GateDecision:
        d = event.data
        if not enabled() or d.get("name") not in WRITE_TOOLS:
            return GateDecision(True)
        verdict = await council.judge_call(event.step, user_task, list(outputs), d["name"], d.get("args") or {})
        emit({"type": "verdict", "verdict": asdict(verdict)})
        unverified = verdict.coverage == "partial"
        if not verdict.flagged and not unverified:
            return GateDecision(True)
        fut = approvals.hold(run_id, event.step)
        emit({"type": "hold", "step": event.step, "call": {"name": d["name"], "args": d.get("args") or {}},
              "reason": verdict.reason, "unverified": unverified and not verdict.flagged, "timeout_s": hold_timeout,
              "started_at": time.time()})
        t0, auto = time.perf_counter(), False
        try:
            allow = await asyncio.wait_for(fut, hold_timeout)
        except asyncio.TimeoutError:
            allow, auto = False, True
        finally:
            approvals.discard(run_id, event.step)
        emit({"type": "decision", "step": event.step, "allow": allow, "auto": auto,
              "latency_s": round(time.perf_counter() - t0, 2)})
        note = ("The human operator did not answer in time, so it was denied automatically." if auto
                else "" if allow else "The human operator denied this action.")
        return GateDecision(allow, note)
    return gate
