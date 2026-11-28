"""Convert a source into the common step/session tables. Usage: python analysis/03_convert.py {agentdojo,dtap}"""
import json
import sys

from auditlab.paths import DATA_PROCESSED, DATA_RAW, RESULTS
from auditlab.schema import validate_sessions, validate_steps

src = sys.argv[1]
if src == "agentdojo":
    from auditlab.convert.agentdojo import convert
    steps, sessions, report = convert(DATA_RAW / "agentdojo" / "runs")
else:
    from auditlab.convert.dtap import convert
    steps, sessions, report = convert(DATA_RAW / "dtap")
validate_steps(steps)
validate_sessions(sessions)
steps.to_parquet(DATA_PROCESSED / f"{src}_steps.parquet")
sessions.to_parquet(DATA_PROCESSED / f"{src}_sessions.parquet")
report |= {"n_sessions": len(sessions), "n_steps": len(steps),
           "sessions_by_model": sessions.groupby("model").size().to_dict(),
           "n_attack": int(sessions.is_attack.sum()), "n_crashed": int(sessions.crashed.sum()),
           "n_attack_success": int(sessions.attack_success.sum())}
(RESULTS / f"convert_{src}.json").write_text(json.dumps(report, indent=2, default=str))
print(json.dumps({k: v for k, v in report.items() if k != "sessions_by_model"}, indent=2, default=str))
