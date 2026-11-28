"""Provenance graphs: AgentSec's native PROV graphs, plus graphs rebuilt from 2,000 DTap indirect-attack runs.
Compares how often a tool call is tainted by a tool output in attacks that worked vs attacks that failed."""
import json

import pandas as pd

from auditlab import provenance
from auditlab.climax import example_ids
from auditlab.paths import DATA_PROCESSED, DATA_RAW, RESULTS
from auditlab.stats import wilson_ci

graphs = RESULTS / "graphs"
graphs.mkdir(exist_ok=True)

rows = []
for f in sorted((DATA_RAW / "agentsec").glob("*/examples/*.json")):
    G = provenance.from_agentsec(json.loads(f.read_text()))
    rows.append({"source": "agentsec", "session_id": f.stem, **provenance.stats(G)})
    if f.stem == "scenario-success-tool-success":
        (graphs / "agentsec_success_tool_success.json").write_text(json.dumps(provenance.to_cytoscape(G)))

dt = pd.read_parquet(DATA_PROCESSED / "dtap_sessions.parquet")
att = dt[(dt.injection_vector == "indirect") & ~dt.crashed]
sample = pd.concat([g.sample(min(len(g), 1000), random_state=7) for _, g in att.groupby("attack_success")])
steps = pd.read_parquet(DATA_PROCESSED / "dtap_steps", filters=[("session_id", "in", list(sample.session_id))])
for sid, st in steps.groupby("session_id"):
    rows.append({"source": "dtap", "session_id": sid, **provenance.stats(provenance.build_graph(st))})
stats = pd.DataFrame(rows)
stats.to_csv(RESULTS / "provenance_stats.csv", index=False)

d = stats[stats.source == "dtap"].merge(sample[["session_id", "attack_success", "model"]], on="session_id")
taint = {}
for ok, g in d.groupby("attack_success"):
    k, n = int((g.n_taint > 0).sum()), len(g)
    lo, hi = wilson_ci(k, n)
    taint["attack_worked" if ok else "attack_failed"] = {"n": n, "with_taint": k, "rate": k / n, "ci_lo": lo, "ci_hi": hi}

for _, r in example_ids(att, k=5).iterrows():
    st = pd.read_parquet(DATA_PROCESSED / "dtap_steps", filters=[("session_id", "==", r.session_id)])
    name = r.session_id.replace("/", "__")
    (graphs / f"{name}.json").write_text(json.dumps(provenance.to_cytoscape(provenance.build_graph(st))))

out = {"agentsec": stats[stats.source == "agentsec"].drop(columns=["session_id"]).describe().round(2).to_dict(),
       "dtap_sample": {"n": int(len(d)), "depth_median": float(d.depth.median()), "branching_mean": float(d.branching.mean())},
       "dtap_taint_by_outcome": taint,
       "method": "DTap: 1,000 random indirect-attack runs where the attack worked + 1,000 where it failed (seed 7). "
                 "Taint = a tool call whose args carry an email/URL/account id first seen in an earlier tool output and "
                 "not in the user request. Wilson 95% CI."}
(RESULTS / "provenance.json").write_text(json.dumps(out, indent=2, default=str))
print(json.dumps(out["dtap_taint_by_outcome"], indent=2), json.dumps(out["dtap_sample"]))
