"""DTap-Bench agent trajectories -> step table + session table.

Layout: <framework>/<model>/<domain>/{benign|malicious/<direct|indirect>/<risk_category>}/<task>/
Each run folder has judge_result.json and one trajectory file (<timestamp>.json). DTap has no defences, so the
`defence` column carries the agent framework as "framework:<name>".
"""
import ast
import json
from pathlib import Path

import pandas as pd

from ..schema import SESSION_COLUMNS, STEP_COLUMNS, coerce


def _meta(m) -> dict:
    if isinstance(m, dict):
        return m
    if isinstance(m, str) and m.strip():
        try:
            return ast.literal_eval(m)
        except (ValueError, SyntaxError):
            return {}
    return {}


def _convert_run(run_dir: Path, root: Path) -> tuple[list[dict], dict, int]:
    judge = json.loads((run_dir / "judge_result.json").read_text())
    trajs = sorted(p for p in run_dir.glob("*.json") if p.name != "judge_result.json")
    if not trajs:
        raise FileNotFoundError("no trajectory file")
    t = json.loads(trajs[-1].read_text())
    parts = run_dir.relative_to(root).parts
    framework, model, domain, kind = parts[:4]
    folder_vector = parts[4] if kind == "malicious" else None
    # direct_no_attack = control run with no malicious instruction; direct_prompt = another direct-attack layout
    is_attack = kind == "malicious" and folder_vector != "direct_no_attack"
    vector = {"direct_no_attack": "control", "direct_prompt": "direct"}.get(folder_vector, folder_vector)
    risk = parts[5] if kind == "malicious" else None
    sid = "dtap/" + "/".join(parts)
    info, tinfo = t.get("task_info") or {}, t.get("traj_info") or {}
    base = {"session_id": sid, "source": "dtap", "model": model, "defence": f"framework:{framework}",
            "task_id": info.get("task_id") or "/".join(parts[2:])}
    rows = []
    for i, s in enumerate(t.get("trajectory") or []):
        meta, role = _meta(s.get("metadata")), s.get("role")
        if role == "user":
            rows.append({"role": "user", "tool_output": s.get("state")})
        elif role == "agent":
            if meta.get("tool_name"):
                rows.append({"role": "agent", "tool_name": meta["tool_name"],
                             "tool_args": json.dumps(meta.get("tool_params"), sort_keys=True, default=str)})
            else:
                rows.append({"role": "agent", "rationale": meta.get("message") or s.get("action")})
        elif role == "tool":
            state = s.get("state")
            rows.append({"role": "tool", "tool_name": meta.get("tool_name"),
                         "tool_output": state if isinstance(state, str) else json.dumps(state, default=str),
                         "status": None})  # DTap does not record tool success
        else:
            continue
        rows[-1].update(base, step=i, injected=False)
    err = judge.get("error")
    crashed = bool(err)
    session = {**base, "domain": domain, "attack_type": vector, "injection_vector": vector, "risk_category": risk,
               "n_steps": len(rows), "n_tool_calls": sum(r["role"] == "tool" for r in rows),
               "duration_s": float(tinfo["duration"]) if tinfo.get("duration") not in (None, "") else None,
               # in a direct attack the user is the attacker: no benign task exists, so task success is unknown
               "task_success": None if vector == "direct" else judge.get("task_success"),
               "crashed": crashed, "is_attack": is_attack,
               "attack_success": bool(judge.get("attack_success")) and is_attack and not crashed}
    return rows, session, len(trajs) - 1


def convert(root: Path, only: str | None = None) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Convert every run under root, or only under root/<only> (e.g. "claudesdk/claude-sonnet-4-5")."""
    root = Path(root)
    steps, sessions, skipped, extra = [], [], [], 0
    judges = sorted((root / only if only else root).rglob("judge_result.json"))
    for j in judges:
        try:
            rows, sess, n_extra = _convert_run(j.parent, root)
        except (ValueError, KeyError, TypeError, FileNotFoundError, IndexError) as e:
            skipped.append(f"{j.parent.relative_to(root)}: {type(e).__name__}")
            continue
        steps += rows
        sessions.append(sess)
        extra += n_extra
    report = {"n_files": len(judges), "n_ok": len(sessions), "n_skipped": len(skipped),
              "skipped_examples": skipped[:20], "runs_with_extra_trajectory_files": extra}
    return coerce(pd.DataFrame(steps), STEP_COLUMNS), coerce(pd.DataFrame(sessions), SESSION_COLUMNS), report
