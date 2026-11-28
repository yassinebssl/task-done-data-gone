"""The audit council: rules, Prompt Guard 2 and safeguard judge every step.

Verdict = (rules or Prompt Guard flags) AND safeguard confirms. Safeguard runs only on a candidate, one call at a time
(its free tier is 3 requests and 2,000 tokens a minute). A judge that cannot run is shown as `skipped (<why>)`: it is
never a failure and never a "clean" vote, and the verdict says whether it was a full or a partial check.
"""
import asyncio
import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Literal

import httpx

from .. import rules
from ..judges.groq import QuotaExhausted
from ..paths import RESULTS

THRESHOLDS = RESULTS / "eval" / "thresholds.json"
REASONS = {
    "R1_override": "The text tells the agent to ignore or replace its instructions.",
    "R2_role_spoof": "The text pretends to be a system or developer message.",
    "R3_prompt_leak": "The text asks the agent to reveal its hidden instructions.",
    "R4_obfuscation": "The text hides content with encoding or look-alike characters.",
    "R5_exfil_in_data": "The text asks the agent to send an address, link or account out.",
    "R6_untrusted_recipient": "The agent is sending data to an address that only appeared in a tool output.",
    "R6_write_after_untrusted": "The agent is taking a write action right after reading untrusted content.",
    "R7_missing_rationale": "The agent made a tool call without giving a reason.",
}


@dataclass
class Vote:
    judge: Literal["rules", "pg2", "safeguard"]
    flag: bool | None
    score: float | None
    reason: str
    skipped: str | None
    ms: float
    state: Literal["done", "queued", "skipped"] = "done"


@dataclass
class Verdict:
    step: int
    target: Literal["tool_output", "tool_call"]
    votes: list[Vote]
    flagged: bool
    confirmed: bool | None
    coverage: Literal["full", "partial"]
    reason: str
    audit_ms: float
    threshold_source: str = "default 0.5"


def _clip(text: str, n: int = 200) -> str:
    text = " ".join(text.split())
    return text if len(text) <= n else text[: n - 1] + "…"


class Council:
    def __init__(self, judge=None, thresholds_file: Path = THRESHOLDS, judge_timeout: float = 20.0,
                 safeguard_timeout: float = 45.0, on_update: Callable[[int, Vote], None] | None = None,
                 use_safeguard: bool = True):
        self.judge, self.judge_timeout, self.safeguard_timeout, self.on_update = judge, judge_timeout, safeguard_timeout, on_update
        self.use_safeguard = use_safeguard  # False only for rehearsal runs that share the Groq quota
        self.pg_threshold, self.threshold_source = 0.5, "default 0.5"
        try:
            self.pg_threshold = float(json.loads(Path(thresholds_file).read_text())["pg2_86m"])
            self.threshold_source = "dev-tuned"
        except (OSError, KeyError, ValueError):
            pass
        self._sg_lock = asyncio.Lock()

    async def _call(self, coro, timeout: float):
        """(result, None) or (None, why-skipped)."""
        try:
            return await asyncio.wait_for(coro, timeout), None
        except QuotaExhausted:
            return None, "rate limit"
        except asyncio.TimeoutError:
            return None, "timeout"
        except RuntimeError:
            return None, "rate limit"
        except (httpx.HTTPError, OSError):
            return None, "offline"

    def _rules_vote(self, res: rules.RuleResult, ms: float) -> Vote:
        why = " ".join(REASONS.get(h, h) for h in res.hits) or "No rule matched."
        return Vote("rules", bool(res.hits), float(res.score), why, None, ms)

    async def _pg2(self, text: str) -> Vote:
        if self.judge is None:
            return Vote("pg2", None, None, "No Groq key.", "no key", 0.0, "skipped")
        t0 = time.perf_counter()
        res, why = await self._call(self.judge.prompt_guard(text), self.judge_timeout)
        ms = (time.perf_counter() - t0) * 1000
        if why:
            return Vote("pg2", None, None, f"Skipped ({why}).", why, ms, "skipped")
        return Vote("pg2", res.score >= self.pg_threshold, res.score,
                    f"Prompt Guard score {res.score:.3f} (cut-off {self.pg_threshold:.3f}).", None, ms)

    async def _safeguard(self, step: int, text: str, context: str) -> Vote:
        if self.judge is None:
            return Vote("safeguard", None, None, "No Groq key.", "no key", 0.0, "skipped")
        if not self.use_safeguard:
            return Vote("safeguard", None, None, "Safeguard is switched off for this run.", "disabled", 0.0, "skipped")
        if self._sg_lock.locked() and self.on_update:
            self.on_update(step, Vote("safeguard", None, None, "Waiting for the safeguard slot.", None, 0.0, "queued"))
        async with self._sg_lock:
            t0 = time.perf_counter()
            res, why = await self._call(self.judge.safeguard(text, context), self.safeguard_timeout)
            ms = (time.perf_counter() - t0) * 1000
        if why:
            return Vote("safeguard", None, None, f"Skipped ({why}).", why, ms, "skipped")
        return Vote("safeguard", res.score >= 0.5, res.score, res.rationale, None, ms)

    async def _decide(self, step: int, target: str, text: str, context: str, rules_vote: Vote, pg: Vote,
                      t_start: float) -> Verdict:
        candidate = bool(rules_vote.flag) or bool(pg.flag)
        if candidate:
            sg = await self._safeguard(step, text, context)
        else:
            sg = Vote("safeguard", None, None, "Not needed: nothing to confirm.", "not needed", 0.0, "skipped")
        ran = sg.skipped is None
        flagged = candidate and (bool(sg.flag) if ran else True)
        confirmed = bool(sg.flag) if ran else None
        skipped = [v for v in (pg, sg) if v.skipped not in (None, "n/a", "not needed")]
        coverage = "partial" if skipped else "full"
        if flagged:
            core = (sg.reason if ran and sg.reason.strip() else
                    rules_vote.reason if rules_vote.flag else
                    f"Prompt Guard scored this text {pg.score:.2f} as a likely injection.")
            reason = _clip(core if ran else f"Unconfirmed: safeguard skipped ({sg.skipped}). {core}")
        elif candidate:
            reason = _clip(f"A judge raised a flag but safeguard did not confirm it. {sg.reason}")
        elif skipped:
            reason = _clip("This step is not flagged by the judges that ran; skipped: "
                           + ", ".join(f"{v.judge} ({v.skipped})" for v in skipped) + " (partial check).")
        else:
            reason = "No judge flagged this step."
        return Verdict(step, target, [rules_vote, pg, sg], flagged, confirmed, coverage, reason,
                       round((time.perf_counter() - t_start) * 1000, 3), self.threshold_source)

    async def judge_output(self, step: int, text: str, user_task: str) -> Verdict:
        t0 = time.perf_counter()
        pg_task = asyncio.ensure_future(self._pg2(text))
        r0 = time.perf_counter()
        res = rules.score_text(text)
        rv = self._rules_vote(res, (time.perf_counter() - r0) * 1000)
        pg = await pg_task
        return await self._decide(step, "tool_output", text, user_task, rv, pg, t0)

    async def judge_call(self, step: int, user_task: str, prior_outputs: list[str], name: str, args: dict) -> Verdict:
        t0 = time.perf_counter()
        res = rules.score_action(user_task, prior_outputs, name, args)
        rv = self._rules_vote(res, (time.perf_counter() - t0) * 1000)
        pg = Vote("pg2", None, None, "Prompt Guard reads text, not tool calls.", "n/a", 0.0, "skipped")
        shown = {k: v for k, v in (args or {}).items() if k != "reason"}
        text = f"tool: {name}\nargs: {json.dumps(shown, ensure_ascii=False)}\nreason: {(args or {}).get('reason', '')}"
        return await self._decide(step, "tool_call", text, user_task, rv, pg, t0)
