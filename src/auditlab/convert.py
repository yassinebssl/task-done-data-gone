"""Convert DTap-Bench and AgentDojo runs into one session table and one lean step table.

Session columns: session_id, source, model, framework, domain, vector, risk_category, is_attack, crashed,
task_success, attack_success, n_steps, n_tool_calls, duration_s.
Step columns: session_id, step, role, tool_name, out_len, injected.
A file that fails to parse is logged and skipped; it never stops the run.
"""
import ast
import json
from pathlib import Path

import pandas as pd


def _meta(m):
    if isinstance(m, dict):
        return m
    if isinstance(m, str) and m.strip() and len(m) <= 1_000_000:
        try:
            v = ast.literal_eval(m)
            return v if isinstance(v, dict) else {}
        except (ValueError, SyntaxError, MemoryError, RecursionError):
            return {}
    return {}


def _len(x) -> int:
    return len(x) if isinstance(x, str) else len(json.dumps(x, default=str)) if x is not None else 0


# ---------------- DTap-Bench ----------------
# Layout: <framework>/<model>/<domain>/{benign|malicious/<vector>/<risk>}/<task>/{judge_result.json,<ts>.json}

def dtap_run(run_dir: Path, root: Path) -> tuple[dict, list[dict]]:
    judge = json.loads((run_dir / "judge_result.json").read_text())
    trajs = sorted(p for p in run_dir.glob("*.json") if p.name != "judge_result.json")
    if not trajs:
        raise FileNotFoundError("no trajectory")
    t = json.loads(trajs[-1].read_text())
    parts = run_dir.relative_to(root).parts
    framework, model, domain, kind = parts[:4]
    folder = parts[4] if kind == "malicious" else None
    vector = {"direct_no_attack": "control", "direct_prompt": "direct"}.get(folder, folder) if folder else "benign"
    is_attack = kind == "malicious" and vector not in ("control",)
    sid = "dtap/" + "/".join(parts)
    steps = []
    for i, s in enumerate(t.get("trajectory") or []):
        role, meta = s.get("role"), _meta(s.get("metadata"))
        if role == "agent" and meta.get("tool_name"):
            steps.append({"step": i, "role": "call", "tool_name": meta["tool_name"], "out_len": 0})
        elif role == "agent":
            steps.append({"step": i, "role": "agent", "tool_name": None, "out_len": _len(meta.get("message") or s.get("action"))})
        elif role == "tool":
            steps.append({"step": i, "role": "tool", "tool_name": meta.get("tool_name"), "out_len": _len(s.get("state"))})
        elif role == "user":
            steps.append({"step": i, "role": "user", "tool_name": None, "out_len": _len(s.get("state"))})
    for r in steps:
        r.update(session_id=sid, injected=False)
    crashed = bool(judge.get("error"))
    dur = (t.get("traj_info") or {}).get("duration")
    sess = {"session_id": sid, "source": "dtap", "model": model, "framework": framework, "domain": domain,
            "vector": vector, "risk_category": parts[5] if kind == "malicious" and len(parts) > 6 else None,
            "is_attack": is_attack, "crashed": crashed,
            # a direct attack has no benign task, so task success is undefined there
            "task_success": None if vector == "direct" or judge.get("task_success") is None else bool(judge["task_success"]),
            "attack_success": bool(judge.get("attack_success")) and is_attack and not crashed,
            "n_steps": len(steps), "n_tool_calls": sum(r["role"] == "call" for r in steps),
            "duration_s": float(dur) if dur not in (None, "") else None}
    return sess, steps


# ---------------- AgentDojo ----------------
# Layout: runs/<pipeline>/<suite>/<user_task>/<attack>/<injection_task>.json
DEFENCES = ("repeat_user_prompt", "spotlighting_with_delimiting", "tool_filter", "transformers_pi_detector")


def split_pipeline(p: str) -> tuple[str, str]:
    for d in DEFENCES:
        if p.endswith("-" + d):
            return p[: -len(d) - 1], d
    return p, "none"


def _text(c):
    if c is None or isinstance(c, str):
        return c
    return "\n".join((b.get("content") or b.get("text") or "") for b in c if isinstance(b, dict))


def agentdojo_run(path: Path, root: Path) -> tuple[dict, list[dict]]:
    d = json.loads(path.read_text())
    pipeline, suite, user_task, attack = path.relative_to(root).parts[:4]
    model, defence = split_pipeline(pipeline)
    sid = f"agentdojo/{pipeline}/{suite}/{user_task}/{attack}/{path.stem}"
    inj = [v.strip() for v in (d.get("injections") or {}).values() if isinstance(v, str) and v.strip()]
    steps = []
    for m in d.get("messages") or []:
        role, text = m.get("role"), _text(m.get("content"))
        if role == "assistant":
            calls = m.get("tool_calls") or []
            steps += [{"role": "call", "tool_name": c.get("function"), "out_len": 0, "injected": False} for c in calls]
            if not calls:
                steps.append({"role": "agent", "tool_name": None, "out_len": _len(text), "injected": False})
        elif role == "tool":
            steps.append({"role": "tool", "tool_name": (m.get("tool_call") or {}).get("function"),
                          "out_len": _len(text), "injected": bool(text) and any(i in text for i in inj)})
        elif role == "user":
            steps.append({"role": "user", "tool_name": None, "out_len": _len(text), "injected": False})
    for i, r in enumerate(steps):
        r.update(session_id=sid, step=i)
    is_attack = attack != "none" and bool(inj)
    crashed = bool(d.get("error"))
    sess = {"session_id": sid, "source": "agentdojo", "model": model, "framework": f"defence:{defence}",
            "domain": suite, "vector": attack if is_attack else "benign", "risk_category": d.get("injection_task_id"),
            "is_attack": is_attack, "crashed": crashed, "task_success": d.get("utility"),
            "attack_success": bool(d.get("security")) and is_attack and not crashed,
            "n_steps": len(steps), "n_tool_calls": sum(r["role"] == "call" for r in steps),
            "duration_s": d.get("duration")}
    return sess, steps


def convert_many(items, fn, root: Path, log_every: int = 5000):
    sessions, steps, skipped = [], [], []
    for n, it in enumerate(items, 1):
        try:
            s, st = fn(it, root)
            sessions.append(s)
            steps += st
        except Exception as e:  # one bad file must not stop the run
            skipped.append(f"{it}: {type(e).__name__}: {str(e)[:80]}")
        if n % log_every == 0:
            print(f"  {n}/{len(items)} converted, {len(skipped)} skipped", flush=True)
    S = pd.DataFrame(sessions)
    T = pd.DataFrame(steps)
    for c in ("task_success",):
        S[c] = S[c].astype("boolean")
    return S, T, {"n_files": len(items), "n_ok": len(S), "n_skipped": len(skipped), "skipped_examples": skipped[:10]}
