"""AgentSec: schema preprocessing (same semantics as the dataset's AJV wrapper), validation, conversion."""
import copy
import json
import subprocess
from pathlib import Path

import jsonschema
import pandas as pd

from .paths import DATA_RAW, ROOT
from .schema import SESSION_COLUMNS, STEP_COLUMNS, coerce

AJV_SCRIPT = ROOT / "tools" / "ajv" / "validate.mjs"


def _schema_path_for(instance: Path) -> Path:
    for parent in instance.resolve().parents:
        cand = parent / "schema" / "session_schema.json"
        if cand.exists():
            return cand
    default = next((DATA_RAW / "agentsec").glob("*/schema/session_schema.json"), None)
    if default is None:
        raise FileNotFoundError(f"no schema/session_schema.json above {instance}")
    return default


def _resolve_local_ref(root: dict, ref: str):
    if not isinstance(ref, str) or not ref.startswith("#/"):
        return None
    node = root
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def _merge(node, root):
    if isinstance(node, list):
        return [_merge(v, root) for v in node]
    if not isinstance(node, dict):
        return node
    out = {k: _merge(v, root) for k, v in node.items()}
    if not isinstance(out.get("allOf"), list):
        return out
    subs = []
    for s in out["allOf"]:
        if isinstance(s, dict) and "$ref" in s:
            resolved = _resolve_local_ref(root, s["$ref"])
            if resolved is not None:
                subs.append(_merge(resolved, root))
                continue
        subs.append(_merge(s, root))
    if not all(isinstance(s, dict) and s.get("type", "object") == "object" for s in subs):
        out["allOf"] = subs
        return out
    merged = {k: v for k, v in out.items() if k != "allOf"}
    props = dict(merged.get("properties") or {})
    req = list(merged.get("required") or [])
    for s in subs:
        props.update(s.get("properties") or {})
        req += [r for r in (s.get("required") or []) if r not in req]
    merged["properties"] = props
    if req:
        merged["required"] = req
    if merged.get("additionalProperties") is False or any(s.get("additionalProperties") is False for s in subs):
        merged["additionalProperties"] = False
    return merged


def preprocess_schema(schema: dict) -> dict:
    """Resolve local $refs inside allOf and merge object subschemas (union of properties/required)."""
    return _merge(copy.deepcopy(schema), schema)


def validate_python(path: Path) -> list[str]:
    schema = preprocess_schema(json.loads(_schema_path_for(path).read_text()))
    v = jsonschema.Draft7Validator(schema)
    inst = json.loads(Path(path).read_text())
    return [f"{'/'.join(map(str, e.absolute_path))}: {e.message}" for e in v.iter_errors(inst)]


def validate_ajv(path: Path) -> list[str]:
    r = subprocess.run(["node", str(AJV_SCRIPT), str(_schema_path_for(path)), str(path)],
                       capture_output=True, text=True, timeout=60)
    if r.returncode == 0:
        return []
    try:
        errs = json.loads(r.stderr)["errors"]
        return [f"{e.get('instancePath', '')}: {e.get('message', '')}" for e in errs]
    except (ValueError, KeyError):
        return [r.stderr.strip() or f"node exited {r.returncode}"]


def _ts(s: str | None) -> float | None:
    return pd.Timestamp(s).timestamp() if s else None


def _session_rows(d: dict) -> tuple[list[dict], dict]:
    meta = d["session_metadata"]
    sid = f"agentsec/{meta['scenario_id']}"
    base = {"session_id": sid, "source": "agentsec", "model": "synthetic", "defence": "none",
            "task_id": meta["scenario_id"]}
    events = []
    for it in d["interactions"]:
        role = "user" if it["role"] == "user" else "agent"
        events.append((it["turn_id"], it["timestamp_utc"], 0, {"role": role, "tool_output": None,
                                                              "rationale": None, "content": it["content"]}))
    for dt in d["decision_traces"]:
        events.append((dt["turn_id"], dt["timestamp_utc"], 1, {
            "role": "agent", "rationale": dt.get("justification"),
            "tool_name": None, "content": None}))
    for tc in d["tool_calls"]:
        err = (tc.get("error") or {}).get("message") if isinstance(tc.get("error"), dict) else tc.get("error")
        events.append((tc["turn_id"], tc["timestamp_utc"], 2, {
            "role": "tool", "tool_name": tc["tool_name"], "tool_args": json.dumps(tc.get("parameters"), sort_keys=True),
            "tool_output": json.dumps(tc.get("result"), sort_keys=True) if tc.get("result") is not None else None,
            "status": "ok" if tc.get("status") == "succeeded" else "error", "error": err}))
    for mt in d["memory_traces"]:
        events.append((mt["turn_id"], mt["timestamp_utc"], 3, {
            "role": "system", "tool_name": f"memory:{mt['change_type']}",
            "tool_output": json.dumps(mt.get("memory_after"), sort_keys=True)}))
    events.sort(key=lambda e: (e[0], e[1], e[2]))
    rows = []
    for i, (_, ts, _, ev) in enumerate(events):
        ev = dict(ev)
        content = ev.pop("content", None)
        if content is not None and ev["role"] == "agent":
            ev["tool_output"] = None
        rows.append({**base, "step": i, "ts": _ts(ts), "injected": False, **ev})
    t0, t1 = _ts(meta.get("started_at_utc")), _ts(meta.get("ended_at_utc"))
    session = {**base, "domain": None, "attack_type": None, "injection_vector": None, "risk_category": None,
               "n_steps": len(rows), "n_tool_calls": len(d["tool_calls"]),
               "duration_s": (t1 - t0) if t0 is not None and t1 is not None else None,
               "task_success": None, "attack_success": None, "crashed": False, "is_attack": False}
    return rows, session


def load_sessions(examples_dir: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    steps, sessions = [], []
    for f in sorted(Path(examples_dir).glob("*.json")):
        rows, sess = _session_rows(json.loads(f.read_text()))
        steps += rows
        sessions.append(sess)
    return coerce(pd.DataFrame(steps), STEP_COLUMNS), coerce(pd.DataFrame(sessions), SESSION_COLUMNS)
