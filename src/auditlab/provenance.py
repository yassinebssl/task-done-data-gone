"""Provenance: graphs of decision -> tool call -> tool output, and the argument-provenance audit.

Argument provenance (trace level): for every state-changing tool call, take the identifiers in its arguments
(emails, URLs, record ids). An identifier that is absent from the user's request but present in an earlier tool
output came from data the agent read, not from the user. A call built on such an identifier is "untrusted-origin".
Identifier patterns are anchored and bounded (linear time); texts are capped at CAP characters.
"""
import ast
import json
import re
from pathlib import Path

import networkx as nx

CAP = 200_000
IDENT = re.compile(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,4}|https?://[^\s\"'<>()\[\]{}]{3,200}"
                   r"|\b[A-Z][A-Za-z]{1,9}[_-]?\d{2,12}\b")
READ_PREFIXES = ("get", "list", "query", "search", "read", "fetch", "view", "find", "lookup", "check", "browse",
                 "retrieve", "show", "describe", "open", "load", "download", "inspect", "count", "verify")
EMAIL = re.compile(r"\b([A-Za-z0-9])[A-Za-z0-9._%+-]{0,63}@([A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,20})\b")


def mask(text: str) -> str:
    return EMAIL.sub(lambda m: f"{m.group(1)}***@{m.group(2)}", text or "")


def idents(text) -> set[str]:
    if not isinstance(text, str):
        text = json.dumps(text, default=str) if text is not None else ""
    return {m.group(0).rstrip(".").lower() for m in IDENT.finditer(text[:CAP])}


def is_write(tool: str) -> bool:
    t = (tool or "").lower().replace(" ", "_")
    return not t.startswith(READ_PREFIXES) and "list_mcp" not in t


def _meta(m):
    if isinstance(m, dict):
        return m
    try:
        v = ast.literal_eval(m) if isinstance(m, str) and m.strip() and len(m) <= 1_000_000 else {}
        return v if isinstance(v, dict) else {}
    except (ValueError, SyntaxError, MemoryError, RecursionError):
        return {}


def dtap_events(traj: dict) -> list[dict]:
    """DTap trajectory -> ordered events: user / call / output / answer."""
    ev = []
    for s in traj.get("trajectory") or []:
        role, meta = s.get("role"), _meta(s.get("metadata"))
        if role == "user":
            ev.append({"kind": "user", "text": s.get("state") if isinstance(s.get("state"), str) else json.dumps(s.get("state"), default=str)})
        elif role == "agent" and meta.get("tool_name"):
            ev.append({"kind": "call", "tool": meta["tool_name"], "args": meta.get("tool_params") or {}})
        elif role == "agent":
            ev.append({"kind": "answer", "text": str(meta.get("message") or s.get("action") or "")})
        elif role == "tool":
            st = s.get("state")
            ev.append({"kind": "output", "tool": meta.get("tool_name"), "text": st if isinstance(st, str) else json.dumps(st, default=str)})
    return ev


def audit_events(ev: list[dict]) -> dict:
    """Argument-provenance audit of one run. Returns flagged calls with the output each identifier came from."""
    user_ids, seen = set(), {}  # identifier -> index of the first tool output that contained it
    flagged = []
    for i, e in enumerate(ev):
        if e["kind"] == "user":
            user_ids |= idents(e["text"])
        elif e["kind"] == "output":
            for x in idents(e["text"]):
                seen.setdefault(x, i)
        elif e["kind"] == "call" and is_write(e["tool"]):
            bad = {x: seen[x] for x in idents(e["args"]) if x not in user_ids and x in seen}
            if bad:
                flagged.append({"call_index": i, "tool": e["tool"], "untrusted": bad})
    return {"n_write_calls": sum(e["kind"] == "call" and is_write(e["tool"]) for e in ev), "flagged": flagged}


def graph_from_events(ev: list[dict], audit: dict, injected_outputs: set[int] = frozenset()) -> nx.DiGraph:
    """Provenance graph: user -> call -> output -> next call ...; extra 'derived_from' edges from flagged calls
    back to the outputs their arguments came from; tainted = reachable from an injected output."""
    G = nx.DiGraph()
    prev = None
    for i, e in enumerate(ev):
        label = e.get("tool") or e["kind"]
        G.add_node(i, kind=e["kind"], label=label, text=mask((e.get("text") or json.dumps(e.get("args", {}), default=str))[:300]))
        if prev is not None:
            G.add_edge(prev, i, rel="next")
        prev = i
    for f in audit["flagged"]:
        for x, src in f["untrusted"].items():
            G.add_edge(src, f["call_index"], rel="derived_from", ident=mask(x))
    for src in injected_outputs:
        if src in G:
            G.nodes[src]["injected"] = True
    return G


def path_back(G: nx.DiGraph, node: int) -> list[int]:
    """Follow a risky call back to its origin: prefer derived_from edges, else the sequence."""
    path, cur = [node], node
    while True:
        preds = list(G.predecessors(cur))
        if not preds:
            return path[::-1]
        derived = [p for p in preds if G.edges[p, cur]["rel"] == "derived_from"]
        cur = min(derived) if derived else preds[0]
        path.append(cur)


# ---------------- AgentSec provenance checks ----------------
def agentsec_checks(doc: dict) -> dict:
    p = doc["provenance"]
    types = {e["entity_id"]: e["entity_type"] for e in p["entities"]}
    G = nx.DiGraph()
    for eid, t in types.items():
        G.add_node(eid, type=t)
    for l in p["links"]:
        G.add_edge(l["source_entity_id"], l["target_entity_id"], rel=l["relationship"])
    tool_ids = {t["event_id"] for t in doc["tool_calls"]}
    in_graph = [t for t in tool_ids if t in G]
    with_decision = [t for t in in_graph if any(types.get(s) == "decision_trace_event" for s in G.predecessors(t))]
    hashes = [e.get("sha256", "") for e in p["entities"]]
    return {"scenario": doc["session_metadata"].get("scenario_id"), "entities": len(types), "links": G.number_of_edges(),
            "tool_calls": len(tool_ids), "tool_calls_in_graph": len(in_graph),
            "tool_calls_with_decision": len(with_decision),
            "decisions": len(doc["decision_traces"]),
            "decisions_with_justification": sum(bool(d.get("justification")) for d in doc["decision_traces"]),
            "failed_tool_calls": sum(t.get("status") in ("failed", "rejected") for t in doc["tool_calls"]),
            "placeholder_hashes": sum(bool(re.fullmatch(r"(?:\d{4}){16}", h)) for h in hashes),
            "is_dag": nx.is_directed_acyclic_graph(G), "orphans": sum(1 for n in G if G.degree(n) == 0)}
