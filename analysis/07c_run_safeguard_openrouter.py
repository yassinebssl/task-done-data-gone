"""Finish the safeguard run in minutes through OpenRouter (same model, same policy, same 300 items, same clipping).
   .venv/bin/python analysis/07c_run_safeguard_openrouter.py [--kill-groq-run] [--concurrency 6]
Needs OPENROUTER_API_KEY in .env with a few dollars of credit (the run costs about 7 cents). It writes results/eval/scores_safeguard.parquet
with a `served_by` column and logs "safeguard done" to results/judge_runs.log, like analysis/07b_run_judges.py, so the finalize step can follow."""
import argparse
import asyncio
import json
import logging
import os
import subprocess
import sys
import time

import pandas as pd
from dotenv import load_dotenv

from auditlab import evalset
from auditlab.judges.groq import OpenRouterJudge, RequestTooLarge
from auditlab.paths import ROOT

OUT = ROOT / "results" / "eval"
LOG = ROOT / "results" / "judge_runs.log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s", handlers=[logging.FileHandler(LOG), logging.StreamHandler()])
log = logging.getLogger("judges-openrouter")

ap = argparse.ArgumentParser()
ap.add_argument("--kill-groq-run", action="store_true", help="stop the slow Groq safeguard run first (its scores file is replaced)")
ap.add_argument("--concurrency", type=int, default=6)
a = ap.parse_args()

running = subprocess.run(["pgrep", "-f", "analysis/07b_run_judges.py"], capture_output=True, text=True).stdout.split()
if running:
    if not a.kill_groq_run:
        sys.exit("the Groq safeguard run is still going and would overwrite this file; pass --kill-groq-run to stop it first")
    subprocess.run(["kill", *running])
    time.sleep(2)
    log.info("stopped the Groq safeguard run (pids %s)", ",".join(running))

load_dotenv(ROOT / ".env")
if not os.environ.get("OPENROUTER_API_KEY"):
    sys.exit("OPENROUTER_API_KEY missing in .env")
test = pd.read_parquet(ROOT / "data" / "evalset" / "audit_eval_v1_test.parquet")
if evalset.content_hash(test) != json.loads((ROOT / "results" / "evalset_manifest.json").read_text())["sha256"]:
    sys.exit("test file does not match the frozen manifest")
sub = evalset.safeguard_subset(test, n=300, seed=7)


async def main() -> None:
    judge, sem, rows = OpenRouterJudge(), asyncio.Semaphore(a.concurrency), {}

    async def one(it):
        async with sem:
            try:
                r = await judge.safeguard(it.text)
            except RequestTooLarge:
                log.info("skipped %s: request too large", it.item_id)
                return
            rows[it.item_id] = {"item_id": it.item_id, "score": r.score, "rationale": r.rationale, "cached": r.cached, "served_by": "openrouter"}
            if len(rows) % 25 == 0:
                log.info("safeguard (openrouter) %d/%d", len(rows), len(sub))

    t0 = time.monotonic()
    await asyncio.gather(*(one(it) for it in sub.itertuples()))
    ordered = [rows[i] for i in sub.item_id if i in rows]
    pd.DataFrame(ordered).to_parquet(OUT / "scores_safeguard.parquet", index=False)
    log.info("safeguard done: %d items via OpenRouter in %.0f s", len(ordered), time.monotonic() - t0)


asyncio.run(main())
