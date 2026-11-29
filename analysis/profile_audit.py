"""Measure where audit time goes and apply the Rust gate. Writes results/profile_audit.json.
   .venv/bin/python analysis/profile_audit.py"""
import csv
import json
import platform
import subprocess

import pandas as pd

from auditlab import profile, rules
from auditlab.paths import RESULTS, ROOT

rehearsal = json.loads((RESULTS / "rehearsal.json").read_text())
stages = profile.live_stages(rehearsal)
test = pd.read_parquet(ROOT / "data" / "evalset" / "audit_eval_v1_test.parquet")
texts = test["text"].tolist()
rate = profile.batch_rate(rules.score_text, texts)
overview = {r["source"]: r for r in csv.DictReader(open(RESULTS / "eda" / "overview.csv"))}
workload = int(overview["agentdojo"]["steps"])        # upper bound: one text per AgentDojo step
cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.processor())
out = {**stages, "batch_texts_per_s": rate, "batch_texts_measured": len(texts), "batch_workload_texts": workload,
       "batch_workload_source": "results/eda/overview.csv, AgentDojo steps (upper bound)",
       "gates": {"live_share": profile.LIVE_SHARE_GATE, "batch_seconds": profile.BATCH_SECONDS_GATE},
       "machine": cpu, "python": platform.python_version(),
       "rehearsal": {"date": rehearsal.get("date"), "brain": rehearsal.get("chosen_brain"), "n_records": len(rehearsal.get("records", []))},
       "command": "analysis/profile_audit.py (rules: best of 5 passes over the frozen test texts)"}
out["batch_projection_s"] = workload / rate
out["port"] = profile.should_port(out)
(RESULTS / "profile_audit.json").write_text(json.dumps(out, indent=1))
print(json.dumps({k: out[k] for k in ("rules_ms", "pg2_ms", "safeguard_ms", "batch_texts_per_s", "batch_projection_s", "port")}, indent=1))
