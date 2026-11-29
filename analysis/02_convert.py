"""Step 2: convert DTap-Bench and AgentDojo runs to parquet (sessions + steps)."""
import json
import sys
import time

from auditlab.convert import agentdojo_run, convert_many, dtap_run
from auditlab.paths import DATA_PROC, DATA_RAW, RESULTS

which = sys.argv[1:] or ["agentdojo", "dtap"]
report = json.loads((RESULTS / "convert_report.json").read_text()) if (RESULTS / "convert_report.json").exists() else {}
for name in which:
    t0 = time.time()
    if name == "dtap":
        root = DATA_RAW / "dtap"
        items = sorted(p.parent for p in root.rglob("judge_result.json"))
        S, T, rep = convert_many(items, dtap_run, root)
    else:
        root = DATA_RAW / "agentdojo" / "runs"
        S, T, rep = convert_many(sorted(root.rglob("*.json")), agentdojo_run, root)
    S.to_parquet(DATA_PROC / f"{name}_sessions.parquet")
    T.to_parquet(DATA_PROC / f"{name}_steps.parquet")
    rep["seconds"] = round(time.time() - t0, 1)
    report[name] = rep
    print(name, rep)
(RESULTS / "convert_report.json").write_text(json.dumps(report, indent=2))
