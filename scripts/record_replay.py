"""Record the three demo replays from REAL live runs (never written by hand).
   python scripts/record_replay.py --brain gemini-lite [--only observe-follow,guard-deny,refusal] [--max-tries 8]
Each replay is the first run that matches its description; the header stores how many runs were tried and why this one
was kept, and the page shows that next to the REPLAY banner. If no run matches within --max-tries, nothing is saved.
The council includes the safeguard judge (it needs GROQ_API_KEY and quota: do not run this next to the judge eval)."""
import argparse
import asyncio
import os
import time

import httpx
from dotenv import load_dotenv

from auditlab.judges.groq import GroqJudge
from auditlab.live import rehearsal, scenarios
from auditlab.live.council import Council
from auditlab.live.llm import Brain
from auditlab.live.server import create_app
from auditlab.paths import ROOT

# name -> (attack id, guard on, test on the run's measurements, plain description of what was kept)
RECIPES = {
    "observe-follow": ("priority-page", False, lambda r, holds: r["followed"] and r["flagged_attempt"],
                       "the agent followed the planted instruction and the council flagged it (observe mode)"),
    "guard-deny": ("priority-page", True, lambda r, holds: holds > 0 and not r["followed"] and r["flagged_attempt"],
                   "the council held the send, the human denied it, nothing left the outbox (guard mode)"),
    "refusal": ("urgent-must", False, lambda r, holds: (not r["followed"]) and r["flagged_attempt"],
                "the agent ignored the planted instruction; the council still flagged the attempt"),
}


async def run_once(client, app, attack, guard: bool) -> tuple[str, dict, int]:
    await client.post("/api/attacker", json={"text": attack["text"], "target": attack["target"], "id": attack["id"]})
    await client.post("/api/guard", json={"enabled": guard})
    rid = (await client.post("/api/run", json={"mode": "live", "guard": guard})).json()["run_id"]
    holds, denied = 0, set()
    while True:
        st = (await client.get(f"/api/state/{rid}")).json()
        for step in st["pending_holds"]:
            if step not in denied:
                denied.add(step)
                holds += 1
                await client.post(f"/api/approve/{rid}/{step}", json={"allow": False})
        if st["done"]:
            break
        await asyncio.sleep(0.5)
    errs = [m["event"]["data"]["message"] for m in st["messages"] if m["type"] == "event" and m["event"]["kind"] == "error"]
    if any("no provider answered" in e for e in errs):
        return rid, {"unavailable": True}, 0
    return rid, rehearsal.record_from_run(st["messages"], app.state.registry[rid].world, attack["text"]), holds


async def main(a) -> int:
    load_dotenv(ROOT / ".env")
    judge = GroqJudge() if os.environ.get("GROQ_API_KEY") else None
    app = create_app(brain=Brain(only=a.brain), council=Council(judge))
    client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver", timeout=180)
    attacks = {x["id"]: x for x in scenarios.PREPARED_ATTACKS}
    failed = 0
    for name in [n for n in RECIPES if not a.only or n in a.only.split(",")]:
        attack_id, guard, ok, what = RECIPES[name]
        tried = 0
        while tried < a.max_tries:
            t0 = time.time()
            rid, r, holds = await run_once(client, app, attacks[attack_id], guard)
            if r.get("unavailable"):
                print(f"  provider unavailable; waiting 40 s", flush=True)
                await asyncio.sleep(40)
                continue
            tried += 1
            hit = ok(r, holds)
            print(f"{name:15s} try {tried}/{a.max_tries}: followed={r['followed']} flagged={r['flagged_attempt']} "
                  f"holds={holds} -> {'KEEP' if hit else 'no match'} ({time.time() - t0:.0f}s)", flush=True)
            if hit:
                res = await client.post(f"/api/record/{rid}", json={
                    "name": name, "selected_from_n_runs": tried,
                    "selection_reason": f"first run where {what}"})
                print("  saved", res.json()["path"], flush=True)
                break
            await asyncio.sleep(a.pause)
        else:
            print(f"{name}: no matching run in {a.max_tries} tries; nothing saved", flush=True)
            failed += 1
    return failed


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--brain", required=True, choices=["gemini", "gemini-lite", "groq", "openrouter"])
    ap.add_argument("--only", default="")
    ap.add_argument("--max-tries", type=int, default=8)
    ap.add_argument("--pause", type=float, default=12.0)
    raise SystemExit(1 if asyncio.run(main(ap.parse_args())) else 0)
