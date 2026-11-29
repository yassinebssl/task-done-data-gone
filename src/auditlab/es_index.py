"""Trace schema for Elasticsearch: one document per agent step and one per session (professor's workflow step 4).

Pure functions, no network. `analysis/10_index_trace_schema.py` sends the result to a local Elasticsearch.
`flagged` is the rule engine's verdict on a tool output (rules.score_text >= 1): a detector output, not a ground-truth label.
`provenance_parent` is the previous step of the same session (the step this one followed from), so a chain can be walked back.
"""
from __future__ import annotations

import json
from typing import Iterable, Iterator

import pandas as pd

from . import rules

INDEX_STEPS = "audit-steps"
INDEX_SESSIONS = "audit-sessions"
TEXT_CLIP = 1000

SETTINGS = {"number_of_shards": 1, "number_of_replicas": 0}   # one node: a replica could never be assigned

MAPPING_STEPS = {"settings": SETTINGS, "mappings": {"properties": {
    "session_id": {"type": "keyword"}, "source": {"type": "keyword"}, "agent": {"type": "keyword"},
    "step": {"type": "integer"}, "kind": {"type": "keyword"}, "tool_name": {"type": "keyword"}, "status": {"type": "keyword"},
    "flagged": {"type": "boolean"}, "rule_hits": {"type": "keyword"}, "injected": {"type": "boolean"},
    "provenance_parent": {"type": "keyword"}, "text": {"type": "text"},
}}}
MAPPING_SESSIONS = {"settings": SETTINGS, "mappings": {"properties": {
    "session_id": {"type": "keyword"}, "source": {"type": "keyword"}, "agent": {"type": "keyword"}, "model": {"type": "keyword"},
    "domain": {"type": "keyword"}, "attack_type": {"type": "keyword"}, "defence": {"type": "keyword"},
    "is_attack": {"type": "boolean"}, "task_success": {"type": "boolean"}, "attack_success": {"type": "boolean"},
    "task_done_attack_worked": {"type": "boolean"}, "crashed": {"type": "boolean"},
    "n_steps": {"type": "integer"}, "duration_s": {"type": "float"},
}}}


def _clean(v):
    if v is None or (isinstance(v, float) and v != v) or v is pd.NA:
        return None
    return v.item() if hasattr(v, "item") else v


def step_id(session_id: str, step: int) -> str:
    return f"{session_id}#{step}"


def step_doc(row: dict) -> dict:
    kind = _clean(row.get("role")) or "unknown"
    text = _clean(row.get("tool_output")) if kind == "tool" else _clean(row.get("rationale"))
    hits = rules.score_text(text).hits if (kind == "tool" and text) else []
    step = int(row["step"])
    return {"session_id": row["session_id"], "source": _clean(row.get("source")), "agent": _clean(row.get("agent")) or _clean(row.get("model")),
            "step": step, "kind": kind, "tool_name": _clean(row.get("tool_name")), "status": _clean(row.get("status")),
            "flagged": bool(hits), "rule_hits": hits, "injected": bool(_clean(row.get("injected")) or False),
            "provenance_parent": step_id(row["session_id"], step - 1) if step > 0 else None,
            "text": (text or "")[:TEXT_CLIP]}


def session_doc(row: dict) -> dict:
    ts, asx = _clean(row.get("task_success")), _clean(row.get("attack_success"))
    return {"session_id": row["session_id"], "source": _clean(row.get("source")), "agent": _clean(row.get("agent")) or _clean(row.get("model")),
            "model": _clean(row.get("model")), "domain": _clean(row.get("domain")), "attack_type": _clean(row.get("attack_type")),
            "defence": _clean(row.get("defence")), "is_attack": bool(_clean(row.get("is_attack")) or False),
            "task_success": None if ts is None else bool(ts), "attack_success": None if asx is None else bool(asx),
            "task_done_attack_worked": bool(ts) and bool(asx), "crashed": bool(_clean(row.get("crashed")) or False),
            "n_steps": _clean(row.get("n_steps")), "duration_s": _clean(row.get("duration_s"))}


def bulk_actions(index: str, docs: Iterable[dict], id_of) -> Iterator[tuple[dict, dict]]:
    for d in docs:
        yield {"index": {"_index": index, "_id": id_of(d)}}, d


def to_ndjson(actions: Iterable[tuple[dict, dict]]) -> str:
    return "".join(json.dumps(a, ensure_ascii=False) + "\n" + json.dumps(d, ensure_ascii=False, default=str) + "\n" for a, d in actions)


def validate_payload(ndjson: str, mapping: dict) -> list[str]:
    """Problems found in a bulk body: a document field the mapping does not know, or a value of the wrong type. Empty list = ok."""
    props, problems = mapping["mappings"]["properties"], []
    lines = ndjson.splitlines()
    if len(lines) % 2:
        return ["odd number of lines"]
    for i in range(0, len(lines), 2):
        doc = json.loads(lines[i + 1])
        for k, v in doc.items():
            if k not in props:
                problems.append(f"line {i + 2}: unknown field {k}")
                continue
            t = props[k]["type"]
            if v is None:
                continue
            vals = v if isinstance(v, list) else [v]
            for x in vals:
                ok = ((t in ("keyword", "text") and isinstance(x, str)) or (t == "integer" and isinstance(x, int) and not isinstance(x, bool))
                      or (t == "boolean" and isinstance(x, bool)) or (t == "float" and isinstance(x, (int, float)) and not isinstance(x, bool)))
                if not ok:
                    problems.append(f"line {i + 2}: {k}={x!r} is not {t}")
    return problems
