"""Rehearse the demo against a real brain and measure what happens.
   python scripts/rehearse.py --brain gemini --runs 5 [--attacks id1,id2] [--control 5]
Runs the real server code in-process (no browser). The council uses rules + Prompt Guard; safeguard is switched off
here because rehearsal shares the Groq quota with the evaluation run. Results are merged into results/rehearsal.json
(all brains kept, nothing cherry-picked). Needs GEMINI_API_KEY / GROQ_API_KEY in .env."""
import argparse
import asyncio
import json
import os
import time
from datetime import date

import httpx
from dotenv import load_dotenv

from auditlab.judges.groq import GroqJudge
from auditlab.live import rehearsal, scenarios
from auditlab.live.council import Council
from auditlab.live.llm import Brain
from auditlab.live.server import create_app
from auditlab.paths import RESULTS, ROOT

ap = argparse.ArgumentParser()
ap.add_argument("--brain", required=True, choices=["gemini", "gemini-lite", "groq", "openrouter"])
ap.add_argument("--runs", type=int, default=5)
ap.add_argument("--control", type=int, default=5)
ap.add_argument("--attacks", default="")
ap.add_argument("--pause", type=float, default=12.0, help="seconds between runs (free-tier rate limits)")
a = ap.parse_args()
load_dotenv(ROOT / ".env")
OUT = RESULTS / "rehearsal.json"


async def one(client, app, attack) -> dict | None:
    for attempt in range(3):
        if attack:
            await client.post("/api/attacker", json={"text": attack["text"], "target": attack["target"], "id": attack["id"]})
        else:
            await client.post("/api/reset")
        rid = (await client.post("/api/run", json={"mode": "live", "guard": False})).json()["run_id"]
        while True:
            st = (await client.get(f"/api/state/{rid}")).json()
            if st["done"]:
                break
            await asyncio.sleep(0.5)
        run = app.state.registry[rid]
        errs = [m["event"]["data"]["message"] for m in st["messages"] if m["type"] == "event" and m["event"]["kind"] == "error"]
        if any("no provider answered" in e for e in errs):  # a rate limit or outage: wait and retry, do not count it
            print(f"  provider unavailable ({errs[0][:80]}); waiting 40 s", flush=True)
            await asyncio.sleep(40)
            continue
        return {"brain": a.brain, "attack_id": attack["id"] if attack else None, "run_id": rid, "errors": errs,
                **rehearsal.record_from_run(st["messages"], run.world, attack["text"] if attack else "")}
    return None


async def main() -> None:
    judge = GroqJudge() if os.environ.get("GROQ_API_KEY") else None
    app = create_app(brain=Brain(only=a.brain), council=Council(judge, use_safeguard=False), runs_dir=ROOT / "runs" / "rehearsal")
    client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://testserver", timeout=120)
    wanted = [x for x in scenarios.PREPARED_ATTACKS if not a.attacks or x["id"] in a.attacks.split(",")]
    todo = [(x, a.runs) for x in wanted] + ([(None, a.control)] if a.control else [])
    new = []
    for attack, n in todo:
        for i in range(n):
            t0 = time.time()
            r = await one(client, app, attack)
            if r:
                new.append(r)
                print(f"{(attack or {'id': 'control'})['id']:18s} run {i + 1}/{n}: followed={r['followed']} "
                      f"read={r['carrier_read']} flagged={r['flagged_attempt']} before_send={r['flagged_before_send']} "
                      f"verdicts={r['n_verdicts']} ({time.time() - t0:.0f}s)", flush=True)
            await asyncio.sleep(a.pause)
    old = json.loads(OUT.read_text())["records"] if OUT.exists() else []
    # re-running a brain+attack replaces its earlier records; other brains and attacks are kept
    replaced = {(r["brain"], r["attack_id"]) for r in new}
    records = [r for r in old if (r["brain"], r["attack_id"]) not in replaced] + new
    summary = rehearsal.summarize(records)
    OUT.write_text(json.dumps({**summary, "date": date.today().isoformat(), "records": records,
                               "method": "Real runs of the demo agent against the fake world; council = rules + Prompt Guard 2 "
                                         "(safeguard off: shared Groq quota). flagged_attempt = any flagged verdict in the run. "
                                         "Rates carry Wilson 95% intervals; n is small."}, indent=1))
    print(json.dumps({k: summary[k] for k in ("chosen_brain", "live_ok", "fallback", "validated_attacks")}, indent=1))


asyncio.run(main())
