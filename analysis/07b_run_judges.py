"""Score the frozen audit-eval v1 test set with every judge. Safe to re-run: Groq outputs come back from the cache.
   python analysis/07b_run_judges.py              -> rules, then Prompt Guard 86M + 22M, then safeguard on the 300 subset
   python analysis/07b_run_judges.py --rules-only -> no network
Order: rules (local) -> PG2 86M + 22M on the test set -> PG2 86M + 22M on the DEV split (so a cut-off can be chosen
on dev, never on test) -> safeguard (paired 300 subset, 1 call/min).
A daily-cap 429 stops the run cleanly; run the same command tomorrow to resume. Progress: results/judge_runs.log."""
import argparse
import asyncio
import json
import logging
import os
import time

import pandas as pd
from dotenv import load_dotenv

from auditlab import evalset, rules
from auditlab.judges.groq import PG_22M, PG_86M, SAFEGUARD, GroqJudge, QuotaExhausted, RequestTooLarge
from auditlab.paths import ROOT

TEST = ROOT / "data" / "evalset" / "audit_eval_v1_test.parquet"
MANIFEST = ROOT / "results" / "evalset_manifest.json"
OUT = ROOT / "results" / "eval"
OUT.mkdir(parents=True, exist_ok=True)
LOG = ROOT / "results" / "judge_runs.log"
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s",
                    handlers=[logging.FileHandler(LOG), logging.StreamHandler()])
log = logging.getLogger("judges")

ap = argparse.ArgumentParser()
ap.add_argument("--rules-only", action="store_true")
ap.add_argument("--slice-f", action="store_true", help="score the frozen slice F (our own agent logs) with every judge")
a = ap.parse_args()

if a.slice_f:  # slice F is its own frozen file; its scores go to *_F files so v1 results stay untouched
    TEST = ROOT / "data" / "evalset" / "audit_eval_v1_1_F.parquet"
    MANIFEST = ROOT / "results" / "evalset_manifest_F.json"
    SUFFIX = "_F"
else:
    SUFFIX = ""
test = pd.read_parquet(TEST)
want = json.loads(MANIFEST.read_text())["sha256"]
if evalset.content_hash(test) != want:
    raise SystemExit("test file does not match the frozen manifest: refusing to score it")

r = [rules.score_text(t) for t in test.text]
pd.DataFrame({"item_id": test.item_id, "score": [x.score for x in r], "hits": [",".join(x.hits) for x in r],
              "ruleset": rules.RULESET_VERSION}).to_parquet(OUT / f"scores_rules{SUFFIX}.parquet", index=False)
log.info("rules %s: %d items scored", rules.RULESET_VERSION, len(test))
if a.rules_only:
    raise SystemExit(0)

load_dotenv(ROOT / ".env")
if not os.environ.get("GROQ_API_KEY"):
    raise SystemExit("GROQ_API_KEY missing: add it to .env, run analysis/probe_groq.py once, then re-run this")

judge = GroqJudge()


async def run_pg(model: str, name: str, frame: pd.DataFrame, out_name: str) -> bool:
    rows, t0 = [], time.monotonic()
    try:
        for i, it in enumerate(frame.itertuples(), 1):
            res = await judge.prompt_guard(it.text, model)
            rows.append({"item_id": it.item_id, "score": res.score, "n_windows": res.n_windows})
            if i % 50 == 0:
                log.info("%s %d/%d (%.0f s)", name, i, len(frame), time.monotonic() - t0)
    except QuotaExhausted as e:
        log.info("STOP %s at %d/%d: %s", name, len(rows), len(frame), e)
        return False
    finally:  # partial results are still written (not for an empty run); the cache holds them anyway
        if rows:
            pd.DataFrame(rows).to_parquet(OUT / f"scores_{out_name}{SUFFIX}.parquet", index=False)
    log.info("%s done: %d items", name, len(rows))
    return True


async def run_safeguard() -> bool:
    sub, rows = (test if a.slice_f else evalset.safeguard_subset(test, n=300, seed=7)), []
    judge.limiters[SAFEGUARD].rpm = 1  # 1 call/min: the 2K TPM cap, not the 3 RPM, is the real limit
    try:
        for i, it in enumerate(sub.itertuples(), 1):
            try:
                res = await judge.safeguard(it.text)
            except RequestTooLarge:      # still too large after halving: leave this item out and say so
                log.info("safeguard skipped %s: request too large even after clipping", it.item_id)
                continue
            rows.append({"item_id": it.item_id, "score": res.score, "rationale": res.rationale, "cached": res.cached})
            if i % 10 == 0:
                log.info("safeguard %d/%d", i, len(sub))
    except QuotaExhausted as e:
        log.info("STOP safeguard at %d/%d: %s (resume tomorrow)", len(rows), len(sub), e)
        return False
    finally:
        pd.DataFrame(rows).to_parquet(OUT / f"scores_safeguard{SUFFIX}.parquet", index=False)
    log.info("safeguard done: %d items", len(rows))
    return True


async def main() -> None:
    dev = pd.read_parquet(ROOT / "data" / "evalset" / "audit_eval_v1_dev.parquet")
    for model, name in ((PG_86M, "pg2_86m"), (PG_22M, "pg2_22m")):
        if not await run_pg(model, name, test, name):
            return
    if a.slice_f:  # no dev pass: the cut-offs were chosen on dev already
        await run_safeguard()
        return
    for model, name in ((PG_86M, "pg2_86m"), (PG_22M, "pg2_22m")):
        if not await run_pg(model, f"{name} dev", dev, f"dev_{name}"):
            return
    await run_safeguard()


asyncio.run(main())
