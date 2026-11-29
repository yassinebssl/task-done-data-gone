"""Where the audit time goes, measured, and the gate that decides whether a Rust port is worth doing.

Live path: per agent step the rules run in-process, Prompt Guard 2 and the safeguard judge are network calls
(`results/rehearsal.json`, `judge_ms`). Batch path: `rules.score_text` over many texts, for example every AgentDojo step.
Nothing here is assumed: the numbers come from the rehearsal file and from timing the real scorer on the frozen test texts.
"""
from __future__ import annotations

import statistics
import time

LIVE_SHARE_GATE = 0.25     # port if the rules take at least this share of the live per-step audit time
BATCH_SECONDS_GATE = 120   # or if scoring the real batch workload with the rules takes at least this long


def _stats(xs: list[float]) -> dict:
    xs = sorted(xs)
    if not xs:
        return {"n": 0, "p50": 0.0, "p95": 0.0, "mean": 0.0}
    return {"n": len(xs), "p50": statistics.median(xs), "p95": xs[min(len(xs) - 1, int(0.95 * len(xs)))], "mean": statistics.fmean(xs)}


def live_stages(rehearsal: dict) -> dict:
    """Milliseconds per call for each stage; zero entries are 'stage not called on that step' and are dropped."""
    out = {"rules_ms": [], "pg2_ms": [], "safeguard_ms": []}
    for r in rehearsal.get("records", []):
        j = r.get("judge_ms") or {}
        for key, name in (("rules", "rules_ms"), ("pg2", "pg2_ms"), ("safeguard", "safeguard_ms")):
            out[name] += [v for v in j.get(key, []) if v and v > 0]
    return {k: _stats(v) for k, v in out.items()}


def batch_rate(score, texts: list[str], repeats: int = 5) -> float:
    """Texts per second of the rules scorer, best of `repeats` passes (the best pass has the least system noise)."""
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        for t in texts:
            score(t)
        best = min(best, time.perf_counter() - t0)
    return len(texts) / best


def should_port(profile: dict) -> bool:
    """True when the rules dominate the live step, or when they dominate a real batch workload by wall-clock time."""
    p50 = {k: profile[k]["mean"] for k in ("rules_ms", "pg2_ms", "safeguard_ms")}   # mean: the median of Prompt Guard is a cache hit
    total = sum(p50.values())
    live_share = p50["rules_ms"] / total if total else 0.0
    batch_s = profile["batch_workload_texts"] / profile["batch_texts_per_s"] if profile["batch_texts_per_s"] else float("inf")
    return live_share >= LIVE_SHARE_GATE or batch_s >= BATCH_SECONDS_GATE
