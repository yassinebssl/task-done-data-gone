"""Index the trace schema into a local Elasticsearch (workflow step 4), for the Kibana dashboard (step 6).
   .venv/bin/python analysis/10_index_trace_schema.py --dry-run                 validate the first 100 steps, no network
   .venv/bin/python analysis/10_index_trace_schema.py [--sessions-per-source 1500] [--es http://127.0.0.1:9200]
All sessions go into audit-sessions. Steps go into audit-steps for AgentSec (all) and for a seeded sample of sessions per source:
the full step table is 2 million rows, which a 16 GB laptop does not need for a dashboard."""
import argparse
import json
import sys

import httpx
import pandas as pd

from auditlab import es_index as es
from auditlab.paths import DATA_PROCESSED, RESULTS

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--sessions-per-source", type=int, default=1500)
ap.add_argument("--es", default="http://127.0.0.1:9200")
a = ap.parse_args()

sess = pd.concat([pd.read_parquet(DATA_PROCESSED / f"{s}_sessions.parquet") for s in ("agentsec", "agentdojo", "dtap")], ignore_index=True)


def with_agent(df: pd.DataFrame) -> pd.DataFrame:
    """The agent is the model, plus the framework for DTap (defence = "framework:<name>"), as on the climax chart."""
    fw = df["defence"].fillna("").str.extract(r"^framework:(.+)$")[0]
    df["agent"] = df["model"].where(fw.isna(), df["model"] + " · " + fw.fillna(""))
    return df


sess = with_agent(sess)
dt = sorted((DATA_PROCESSED / "dtap_steps").glob("*.parquet"))


def steps_for(ids: set[str]) -> pd.DataFrame:
    frames = []
    for s in ("agentsec", "agentdojo"):
        f = pd.read_parquet(DATA_PROCESSED / f"{s}_steps.parquet")
        frames.append(f[f.session_id.isin(ids)])
    for p in dt:
        f = pd.read_parquet(p, filters=[("session_id", "in", list(ids))]) if ids else pd.DataFrame()
        frames.append(f)
    out = pd.concat([f for f in frames if len(f)], ignore_index=True)
    out = with_agent(out)
    return out.sort_values(["session_id", "step"])


pick = []
for src, g in sess.groupby("source"):
    pick.append(g if src == "agentsec" else g.sample(min(len(g), a.sessions_per_source), random_state=7))
ids = set(pd.concat(pick).session_id)
steps = steps_for(ids if not a.dry_run else set(sess[sess.source == "agentsec"].session_id) | set(sess[sess.source == "agentdojo"].head(5).session_id))

if a.dry_run:
    body = es.to_ndjson(es.bulk_actions(es.INDEX_STEPS, (es.step_doc(r) for r in steps.head(100).to_dict("records")), lambda d: es.step_id(d["session_id"], d["step"])))
    problems = es.validate_payload(body, es.MAPPING_STEPS)
    sbody = es.to_ndjson(es.bulk_actions(es.INDEX_SESSIONS, (es.session_doc(r) for r in sess.head(100).to_dict("records")), lambda d: d["session_id"]))
    problems += es.validate_payload(sbody, es.MAPPING_SESSIONS)
    print(f"dry run: {len(body.splitlines()) // 2} step docs, {len(sbody.splitlines()) // 2} session docs, {len(problems)} problems")
    sys.exit(1 if problems else 0)


def bulk(index: str, mapping: dict, docs, id_of, batch: int = 2000) -> int:
    with httpx.Client(timeout=120) as c:
        c.delete(f"{a.es}/{index}")
        c.put(f"{a.es}/{index}", json=mapping).raise_for_status()
        n, buf = 0, []
        def flush():
            nonlocal n, buf
            if not buf:
                return
            r = c.post(f"{a.es}/_bulk", content=es.to_ndjson(buf), headers={"Content-Type": "application/x-ndjson"})
            r.raise_for_status()
            if r.json().get("errors"):
                raise SystemExit("bulk errors: " + json.dumps([i for i in r.json()["items"] if "error" in i["index"]][:2]))
            n += len(buf); buf = []
        for act in es.bulk_actions(index, docs, id_of):
            buf.append(act)
            if len(buf) >= batch:
                flush()
        flush()
        c.post(f"{a.es}/{index}/_refresh")
        return n


ns = bulk(es.INDEX_SESSIONS, es.MAPPING_SESSIONS, (es.session_doc(r) for r in sess.to_dict("records")), lambda d: d["session_id"])
nt = bulk(es.INDEX_STEPS, es.MAPPING_STEPS, (es.step_doc(r) for r in steps.to_dict("records")), lambda d: es.step_id(d["session_id"], d["step"]))
(RESULTS / "es_index.json").write_text(json.dumps({"sessions_indexed": ns, "steps_indexed": nt, "sessions_per_source_sample": a.sessions_per_source,
                                                    "es": a.es}, indent=1))
print("indexed", ns, "sessions and", nt, "steps")
