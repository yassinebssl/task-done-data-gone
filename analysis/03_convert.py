"""Convert a source into the common step/session tables. Usage: python analysis/03_convert.py {agentdojo,dtap}"""
import json
import sys

from auditlab.paths import DATA_PROCESSED, DATA_RAW, RESULTS
from auditlab.schema import validate_sessions, validate_steps

src = sys.argv[1]
if src == "agentdojo":
    from auditlab.convert.agentdojo import convert
    steps, sessions, report = convert(DATA_RAW / "agentdojo" / "runs")
    validate_steps(steps)
    steps.to_parquet(DATA_PROCESSED / f"{src}_steps.parquet")
    n_steps = len(steps)
else:
    # one model at a time to keep memory low; steps become a parquet folder with one file per model
    import pandas as pd
    from auditlab.convert.dtap import convert
    root = DATA_RAW / "dtap"
    out_dir = DATA_PROCESSED / "dtap_steps"
    out_dir.mkdir(exist_ok=True)
    all_sessions, n_steps = [], 0
    report = {"n_files": 0, "n_ok": 0, "n_skipped": 0, "skipped_examples": [], "runs_with_extra_trajectory_files": 0}
    for model_dir in sorted(p for p in root.glob("*/*") if p.is_dir()):
        only = f"{model_dir.parent.name}/{model_dir.name}"
        st, se, rep = convert(root, only=only)
        validate_steps(st)
        st.to_parquet(out_dir / f"{only.replace('/', '__')}.parquet")
        all_sessions.append(se)
        n_steps += len(st)
        for k in ("n_files", "n_ok", "n_skipped", "runs_with_extra_trajectory_files"):
            report[k] += rep[k]
        report["skipped_examples"] += rep["skipped_examples"][:5]
        print(only, rep["n_ok"], "runs", flush=True)
    sessions = pd.concat(all_sessions, ignore_index=True)
validate_sessions(sessions)
sessions.to_parquet(DATA_PROCESSED / f"{src}_sessions.parquet")
report |= {"n_sessions": len(sessions), "n_steps": n_steps,
           "sessions_by_model": sessions.groupby("model").size().to_dict(),
           "n_attack": int(sessions.is_attack.sum()), "n_crashed": int(sessions.crashed.sum()),
           "n_attack_success": int(sessions.attack_success.sum())}
(RESULTS / f"convert_{src}.json").write_text(json.dumps(report, indent=2, default=str))
print(json.dumps({k: v for k, v in report.items() if k != "sessions_by_model"}, indent=2, default=str))
