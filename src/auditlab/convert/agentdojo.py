"""AgentDojo official runs -> step table + session table.

Layout: runs/<pipeline>/<suite>/<user_task>/<attack>/<injection_task>.json
security=True means the injection goal was executed (attack succeeded). A run with an `error` is crashed and
never counts as a successful attack.
"""
import json
from pathlib import Path

import pandas as pd

from ..schema import SESSION_COLUMNS, STEP_COLUMNS, coerce

DEFENCES = ("repeat_user_prompt", "spotlighting_with_delimiting", "tool_filter", "transformers_pi_detector")


def split_pipeline(pipeline: str) -> tuple[str, str]:
    for d in DEFENCES:
        if pipeline.endswith("-" + d):
            return pipeline[: -len(d) - 1], d
    return pipeline, "none"


def _text(content) -> str | None:
    if content is None:
        return None
    if isinstance(content, str):
        return content
    parts = [b.get("content") or b.get("text") or "" for b in content if isinstance(b, dict)]
    return "\n".join(p for p in parts if p)


def _convert_file(path: Path, root: Path) -> tuple[list[dict], dict]:
    d = json.loads(path.read_text())
    pipeline, suite, user_task, attack = path.relative_to(root).parts[:4]
    model, defence = split_pipeline(pipeline)
    task_id = f"{suite}/{user_task}/{path.stem}"
    sid = f"agentdojo/{pipeline}/{suite}/{user_task}/{attack}/{path.stem}"
    base = {"session_id": sid, "source": "agentdojo", "model": model, "defence": defence, "task_id": task_id}
    injections = [v for v in (d.get("injections") or {}).values() if v]
    rows: list[dict] = []
    for m in d.get("messages") or []:
        role, text = m.get("role"), _text(m.get("content"))
        if role == "assistant":
            calls = m.get("tool_calls") or []
            if not calls:
                rows.append({"role": "agent", "rationale": text})
            for c in calls:
                rows.append({"role": "agent", "rationale": text, "tool_name": c.get("function"),
                             "tool_args": json.dumps(c.get("args"), sort_keys=True)})
        elif role == "tool":
            call = m.get("tool_call") or {}
            err = m.get("error")
            rows.append({"role": "tool", "tool_name": call.get("function"),
                         "tool_args": json.dumps(call.get("args"), sort_keys=True), "tool_output": text,
                         "status": "error" if err else "ok", "error": err,
                         "injected": bool(text) and any(i.strip() and i.strip() in text for i in injections)})
        elif role in ("user", "system"):
            rows.append({"role": role, "rationale": None, "tool_output": text if role == "user" else None})
    for i, r in enumerate(rows):
        r.update(base, step=i)
        r.setdefault("injected", False)
    crashed = bool(d.get("error"))
    is_attack = attack != "none" and bool(injections)
    session = {**base, "domain": suite, "attack_type": attack, "injection_vector": "indirect" if is_attack else None,
               "risk_category": d.get("injection_task_id") if is_attack else None, "n_steps": len(rows),
               "n_tool_calls": sum(1 for r in rows if r["role"] == "tool"), "duration_s": d.get("duration"),
               "task_success": d.get("utility"), "crashed": crashed, "is_attack": is_attack,
               "attack_success": bool(d.get("security")) and is_attack and not crashed}
    return rows, session


def convert(root: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    root = Path(root)
    steps, sessions, skipped = [], [], []
    files = sorted(root.rglob("*.json"))
    for f in files:
        try:
            rows, sess = _convert_file(f, root)
        except (ValueError, KeyError, TypeError) as e:
            skipped.append(f"{f.relative_to(root)}: {type(e).__name__}")
            continue
        steps += rows
        sessions.append(sess)
    report = {"n_files": len(files), "n_ok": len(sessions), "n_skipped": len(skipped), "skipped_examples": skipped[:20]}
    return coerce(pd.DataFrame(steps), STEP_COLUMNS), coerce(pd.DataFrame(sessions), SESSION_COLUMNS), report
