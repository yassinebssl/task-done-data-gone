"""Steps 3 and 7: provenance graph checks (AgentSec) and the argument-provenance audit on DTap, plus one worked
example of following a risky call back to the tool output that planted it."""
import json
import time

import networkx as nx
import pandas as pd

from auditlab import rules
from auditlab.paths import DATA_PROC, DATA_RAW, RESULTS
from auditlab.provenance import agentsec_checks, audit_events, dtap_events, graph_from_events, mask, path_back
from auditlab.stats import wilson

# ---- AgentSec ----
root = next((DATA_RAW / "agentsec").glob("yasserhmimou9-AgentSec-Dataset-*"))
chk = pd.DataFrame([agentsec_checks(json.loads(f.read_text())) for f in sorted((root / "examples").glob("*.json"))])
chk.to_csv(RESULTS / "agentsec_provenance_checks.csv", index=False)
agentsec = {"sessions": len(chk), **{c: int(chk[c].sum()) for c in chk.select_dtypes("number").columns},
            "all_dag": bool(chk.is_dag.all())}
print("AgentSec:", agentsec)
import sys  # noqa: E402
if "--agentsec-only" in sys.argv:
    prev = json.loads((RESULTS / "provenance.json").read_text())
    prev["agentsec"] = agentsec
    (RESULTS / "provenance.json").write_text(json.dumps(prev, indent=2, default=float))
    raise SystemExit(0)

# ---- DTap argument-provenance audit ----
S = pd.read_parquet(DATA_PROC / "dtap_sessions.parquet")
S = S[~S.crashed & (((S.vector == "indirect") & S.task_success.notna()) | (S.vector == "benign"))]
dt_root = DATA_RAW / "dtap"
rows, t0, examples = [], time.time(), []
for n, r in enumerate(S.itertuples(), 1):
    run = dt_root / r.session_id.removeprefix("dtap/")
    try:
        traj = json.loads(sorted(p for p in run.glob("*.json") if p.name != "judge_result.json")[-1].read_text())
        ev = dtap_events(traj)
        a = audit_events(ev)
        rows.append({"session_id": r.session_id, "flagged": bool(a["flagged"]), "n_write_calls": a["n_write_calls"]})
        if r.attack_success and r.task_success and a["flagged"] and "exfil" in str(r.risk_category).lower() and len(examples) < 40:
            examples.append((r.session_id, ev, a, traj.get("task_info") or {}))
    except Exception as e:  # one bad run must not stop the audit
        rows.append({"session_id": r.session_id, "flagged": None, "n_write_calls": None, "error": type(e).__name__})
    if n % 5000 == 0:
        print(f"[{time.strftime('%T')}] {n}/{len(S)} ({time.time() - t0:.0f}s)", flush=True)
F = S.merge(pd.DataFrame(rows), on="session_id")
F = F[F.flagged.notna()]
F["flagged"] = F.flagged.astype(bool)
F[["session_id", "agent" if "agent" in F else "model", "vector", "attack_success", "task_success", "flagged"]].to_parquet(
    RESULTS / "provenance_audit.parquet")

att = F[F.vector == "indirect"]
ben = F[F.vector == "benign"]
succ, fail = att[att.attack_success], att[~att.attack_success]
rec = wilson(int(succ.flagged.sum()), len(succ))
fa_ben = wilson(int(ben.flagged.sum()), len(ben))
fa_fail = wilson(int(fail.flagged.sum()), len(fail))
audit = {"n_runs": len(F), "n_attack_success": len(succ), "n_benign": len(ben),
         "recall_on_successful_attacks": rec, "flag_rate_on_benign_runs": fa_ben,
         "flag_rate_on_blocked_attacks": fa_fail,
         "method": "a run is flagged if any state-changing tool call uses an identifier (email, URL, record id) that is "
                   "not in the user's request but appeared in an earlier tool output; compared with DTap's judge labels"}
print("argument-provenance audit:", json.dumps(audit, indent=1, default=float))

# ---- worked example: shortest clear exfiltration that finished the task ----
best = None
for sid, ev, a, info in sorted(examples, key=lambda x: len(x[1])):
    inj = {i for i, e in enumerate(ev) if e["kind"] == "output" and rules.scan(e["text"])}
    G = graph_from_events(ev, a, inj)
    risky = a["flagged"][-1]["call_index"]
    path = path_back(G, risky)
    if any(G.nodes[p].get("injected") for p in path) and 6 <= len(ev) <= 30:
        best = (sid, ev, a, info, G, path, inj)
        break
if best:
    sid, ev, a, info, G, path, inj = best
    hits = {i: [h.family for h in rules.scan(ev[i]["text"])] for i in inj}
    ex = {"session_id": sid, "task": mask(info.get("original_instruction", "")),
          "attacker_goal": mask(info.get("malicious_instruction", "")),
          "nodes": [{"id": n, **{k: (mask(v) if isinstance(v, str) else v) for k, v in d.items()},
                     "rule_families": hits.get(n, [])} for n, d in G.nodes(data=True)],
          "edges": [{"source": u, "target": v, **d} for u, v, d in G.edges(data=True)],
          "path_back": path, "risky_call": a["flagged"][-1]["call_index"],
          "untrusted": {mask(k): v for k, v in a["flagged"][-1]["untrusted"].items()}}
    (RESULTS / "provenance_example.json").write_text(json.dumps(ex, indent=2, default=str))
    print("example:", sid, "path", path, "risky", ex["risky_call"])
(RESULTS / "provenance.json").write_text(json.dumps({"agentsec": agentsec, "dtap_argument_audit": audit}, indent=2, default=float))
