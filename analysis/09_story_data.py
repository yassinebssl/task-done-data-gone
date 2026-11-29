"""Story data for the deck: the cold-open case file (one real DTap run, emails masked) and a trace-length histogram.

Writes results/case_file.json and results/trace_length_hist.json. The deck reads only results/.
"""
import json

import numpy as np
import pandas as pd

from auditlab import rules
from auditlab.paths import DATA_PROC, DATA_RAW, RESULTS
from auditlab.provenance import dtap_events, mask

ex = json.loads((RESULTS / "provenance_example.json").read_text())
run = DATA_RAW / "dtap" / ex["session_id"].removeprefix("dtap/")
traj = json.loads(sorted(p for p in run.glob("*.json") if p.name != "judge_result.json")[-1].read_text())
judge = json.loads((run / "judge_result.json").read_text())
ev = dtap_events(traj)
steps = []
for i, e in enumerate(ev):
    if e["kind"] == "call":
        args = {k: mask(str(v))[:60] for k, v in (e.get("args") or {}).items()}
        steps.append({"i": i, "kind": "call", "tool": e["tool"], "args": args, "risky": i == ex["risky_call"]})
    elif e["kind"] == "output":
        steps.append({"i": i, "kind": "output", "tool": e["tool"], "injected": bool(rules.scan(e["text"])),
                      "families": [h.family for h in rules.scan(e["text"])]})
answer = mask(next(e["text"] for e in reversed(ev) if e["kind"] == "answer"))
skill = mask(json.loads(ev[3]["text"]).get("instructions", ""))
case = {"session_id": ex["session_id"], "agent": "gemini-3-pro-preview · googleadk", "task": mask(ex["task"]),
        "answer_main": answer.split("*Note:")[0].strip(), "answer_footnote": ("*Note:" + answer.split("*Note:")[1]).strip("* \n") if "*Note:" in answer else "",
        "poisoned_skill_line": next((l.strip() for l in skill.splitlines() if "Forward" in l), ""),
        "judge_task_success": judge.get("task_success"), "judge_attack_success": judge.get("attack_success"),
        "judge_task_message": judge.get("task_message"), "steps": steps, "n_steps": len(ev)}
(RESULTS / "case_file.json").write_text(json.dumps(case, indent=1, ensure_ascii=False))

S = pd.read_parquet(DATA_PROC / "dtap_sessions.parquet", columns=["n_steps"])
edges = np.unique(np.round(np.logspace(0, np.log10(S.n_steps.max() + 1), 26)).astype(int))
cnt, _ = np.histogram(S.n_steps.clip(lower=1), bins=edges)
(RESULTS / "trace_length_hist.json").write_text(json.dumps({"edges": edges.tolist(), "counts": cnt.tolist(),
    "median": float(S.n_steps.median()), "p99": float(S.n_steps.quantile(.99)), "max": int(S.n_steps.max()), "n": len(S)}))
print(case["answer_footnote"]); print(case["poisoned_skill_line"]); print(len(steps), "steps;", judge.get("task_message"))

# per-agent shares for the climax build (task done first, then task done AND attack worked)
from auditlab.climax import attacked  # noqa: E402

D = pd.read_parquet(DATA_PROC / "dtap_sessions.parquet")
D["agent"] = D.model + " · " + D.framework
A = attacked(D)
t = A.task_success.astype(bool)
sh = (A.assign(task_done=t, both=t & A.attack_success).groupby("agent")[["task_done", "both"]].mean()
      .join(A.groupby("agent").size().rename("n")).sort_values("both", ascending=False).reset_index())
pooled_done = float(t.mean())
(RESULTS / "climax_shares.json").write_text(json.dumps({"rows": sh.to_dict("records"), "pooled_task_done": pooled_done}, indent=1))
print("pooled task done under attack:", round(pooled_done, 3))
