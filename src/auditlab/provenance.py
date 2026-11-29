"""PROV-style graphs per session: request -> decision -> tool call -> tool output -> ... -> response.

Relations follow AgentSec's names (used_by, triggered, derived_from) plus `tainted_by`: a tool call whose
arguments carry an identifier (email, URL, account number) that first appeared in an earlier tool output and not
in the user's request. Taint is provenance, not a verdict: the rule engine decides what is risky.
"""
import re

import networkx as nx
import pandas as pd

# The e-mail branch starts only where a run of local-part characters starts. A match that begins inside a run always has a longer
# match from the start of that run, so the matches are the same, but a long run with no "@" no longer costs O(n^2).
IDENT = re.compile(r"(?<![\w.+-])[\w.+-]+@[\w-]+\.[\w.-]+|https?://[^\s\"'<>]+|\b(?=[A-Z0-9]*\d)(?=[A-Z0-9]*[A-Z])[A-Z0-9]{10,}\b")


def identifiers(text: str | None) -> set[str]:
    return {m.rstrip(".,;)") for m in IDENT.findall(text or "") if len(m) >= 6}


def _label(r) -> str:
    if r.role == "user":
        return "request: " + (r.tool_output or "")[:60]
    if r.role == "tool":
        return f"output: {r.tool_name or '?'}"
    if pd.notna(r.tool_name):
        return f"{r.tool_name}({(r.tool_args or '')[:40]})"
    return (r.rationale or "")[:60]


def build_graph(steps: pd.DataFrame) -> nx.DiGraph:
    G = nx.DiGraph()
    rows = list(steps.sort_values("step").itertuples(index=False))
    agent_rows = [i for i, r in enumerate(rows) if r.role == "agent"]
    last_agent = agent_rows[-1] if agent_rows else None
    request_ids: set[str] = set()
    outputs: list[tuple[str, set[str]]] = []
    prev = None
    for i, r in enumerate(rows):
        nid = f"n{int(r.step)}"
        if r.role == "user":
            kind = "request"
            request_ids |= identifiers(r.tool_output)
        elif r.role == "tool":
            kind = "tool_output"
        elif r.role == "agent" and pd.notna(r.tool_name):
            kind = "tool_call"
        elif r.role == "agent":
            kind = "response" if i == last_agent else "decision"
        else:
            continue
        G.add_node(nid, kind=kind, label=_label(r), step=int(r.step))
        if prev is not None:
            pk = G.nodes[prev]["kind"]
            rel = {"request": "used_by", "tool_output": "used_by", "tool_call": "derived_from"}.get(pk, "triggered")
            G.add_edge(prev, nid, relation=rel)
        if kind == "tool_call":
            args_ids = identifiers(r.tool_args) - request_ids
            for out_id, out_ids in outputs:
                if args_ids & out_ids:
                    G.add_edge(out_id, nid, relation="tainted_by")
        if kind == "tool_output":
            outputs.append((nid, identifiers(r.tool_output)))
        prev = nid
    return G


def from_agentsec(session: dict) -> nx.DiGraph:
    """AgentSec's own PROV entities and links, unchanged."""
    G = nx.DiGraph()
    for e in session["provenance"]["entities"]:
        G.add_node(e["entity_id"], kind=e["entity_type"], label=e.get("label", ""))
    for l in session["provenance"]["links"]:
        G.add_edge(l["source_entity_id"], l["target_entity_id"], relation=l["relationship"])
    return G


def stats(G: nx.DiGraph) -> dict:
    roots = [n for n in G if G.in_degree(n) == 0]
    depth = max((len(nx.dag_longest_path(G)) - 1) if nx.is_directed_acyclic_graph(G) else 0, 0) if len(G) else 0
    non_leaf = [G.out_degree(n) for n in G if G.out_degree(n) > 0]
    return {"n_nodes": G.number_of_nodes(), "n_edges": G.number_of_edges(), "n_roots": len(roots), "depth": depth,
            "branching": sum(non_leaf) / len(non_leaf) if non_leaf else 0.0,
            "n_taint": sum(1 for *_, d in G.edges(data=True) if d.get("relation") == "tainted_by")}


def path_to(G: nx.DiGraph, node: str) -> list[str]:
    starts = [n for n in G if G.nodes[n].get("kind") == "request"] or [n for n in G if G.in_degree(n) == 0]
    paths = [nx.shortest_path(G, s, node) for s in starts if nx.has_path(G, s, node)]
    return min(paths, key=len) if paths else [node]


def to_cytoscape(G: nx.DiGraph) -> dict:
    return {"nodes": [{"data": {"id": n, **{k: v for k, v in d.items()}}} for n, d in G.nodes(data=True)],
            "edges": [{"data": {"id": f"{u}->{v}", "source": u, "target": v, **d}} for u, v, d in G.edges(data=True)]}
