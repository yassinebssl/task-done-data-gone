"""Tracer: turns the agent's events into an AgentSec-shaped session and into the common step table.

The agent has no memory store and keeps no separate state, so `memory_traces` and `state_traces` are empty lists. Each
tool call becomes one decision trace (its `reason` is the justification; the schema forbids an empty one, so a missing
reason is written as "(none given)" while the step table keeps the rationale empty for the rule engine) and one tool
call. Entity ids are uuid5 values from the run id, so replaying a run gives identical ids.
"""
import hashlib
import json
import platform
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from ..paths import RUNS
from ..schema import STEP_COLUMNS, coerce
from .agent import Event

NO_REASON = "(none given)"
ROLE = {"user": "user", "decision": "assistant", "final": "assistant", "error": "system"}


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


class Tracer:
    def __init__(self, run_id: str, brain: str, attack_id: str | None = None, out_dir: Path | None = None,
                 attack_text: str = "", agent_id: str = "agent-main"):
        self.run_id, self.brain, self.attack_id, self.agent_id = run_id, brain, attack_id, agent_id
        self.out_dir, self.attack_text = Path(out_dir) if out_dir else None, attack_text
        self.events: list[Event] = []

    def add(self, event: Event) -> None:
        self.events.append(event)
        if self.out_dir:
            self.out_dir.mkdir(parents=True, exist_ok=True)
            with open(self.out_dir / f"{self.run_id}.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps({"kind": event.kind, "step": event.step, "data": event.data, "ts": event.ts},
                                   ensure_ascii=False) + "\n")

    # --- AgentSec session -------------------------------------------------------------------------------------
    def session(self) -> dict:
        ns = uuid.uuid5(uuid.NAMESPACE_URL, f"auditlab-live:{self.run_id}")

        def uid(kind: str, n: int) -> str:
            return str(uuid.uuid5(ns, f"{kind}:{n}"))

        interactions, decisions, calls, entities, links = [], [], [], [], []
        by_call: dict[str, tuple[dict, float, str]] = {}
        prev: str | None = None

        def base(e: Event) -> dict:
            return {"session_id": self.run_id, "agent_id": self.agent_id, "turn_id": e.step + 1,
                    "timestamp_utc": _iso(e.ts)}

        def entity(eid: str, kind: str, label: str, sha: str) -> None:
            entities.append({"entity_id": eid, "entity_type": kind, "label": label, "sha256": sha})

        def link(e: Event, src: str | None, dst: str, rel: str, why: str) -> None:
            if src:
                links.append({"link_id": uid("lk", len(links)), **base(e), "source_entity_id": src,
                              "target_entity_id": dst, "relationship": rel, "justification": why})

        for e in self.events:
            d = e.data
            if e.kind in ROLE or e.kind == "tool_result":
                role = ROLE.get(e.kind, "tool")
                content = str(d.get("content", d.get("message", d.get("output", ""))))
                eid = uid("ix", e.step)
                interactions.append({**base(e), "event_id": eid, "role": role, "content": content,
                                     "content_type": "text/plain", "message_hash_sha256": _sha(content)})
                label = {"user": "user_request", "decision": "assistant_note", "final": "final_answer",
                         "error": "run_error"}.get(e.kind, f"tool_output:{d.get('name', 'unknown')}")
                entity(eid, "interaction_event", label, _sha(content))
                if e.kind == "tool_result":
                    info = by_call.get(d.get("call_id", ""))
                    if info:
                        tc, t0, tc_id = info
                        link(e, tc_id, eid, "generated", "The tool call produced this output.")
                        tc["status"] = "succeeded" if d.get("ok") else "failed"
                        if not d.get("ok"):
                            tc["error"] = {"message": content[:500] or "failed"}
                        tc["duration_ms"] = max(0, int((e.ts - t0) * 1000))
                    else:
                        link(e, prev, eid, "used_by", "Earlier context informed this output.")
                    prev = eid
                elif e.kind == "error":
                    link(e, prev, eid, "caused", "The run stopped with this error.")
                elif e.kind in ("user", "decision"):
                    link(e, prev, eid, "used_by", "Earlier context informed this message.")
                    prev = eid
                elif e.kind == "final":
                    link(e, prev, eid, "used_by", "The last tool output informed the final answer.")
            elif e.kind == "tool_call":
                name, reason = str(d.get("name", "")), str(d.get("reason") or "")
                dec_id, tc_id = uid("dec", e.step), uid("tc", e.step)
                decisions.append({**base(e), "event_id": dec_id, "intent": name or "unknown",
                                  "justification": reason or NO_REASON,
                                  "decision": {"name": "tool_choice", "selected_option": name or "unknown"},
                                  "resulting_actions": [tc_id]})
                tc = {**base(e), "event_id": tc_id, "tool_name": name or "unknown",
                      "parameters": d.get("args") or {}, "status": "proposed"}
                calls.append(tc)
                by_call[d.get("call_id", f"step-{e.step}")] = (tc, e.ts, tc_id)
                entity(dec_id, "decision_trace_event", f"decision:{name}", _sha(f"{name}:{reason}"))
                entity(tc_id, "tool_call_event", f"tool_call:{name}", _sha(json.dumps(tc["parameters"], sort_keys=True)))
                link(e, prev, dec_id, "used_by", "Earlier context informed this decision.")
                link(e, dec_id, tc_id, "triggered", "The decision led to this tool call.")
                prev = None
            elif e.kind == "blocked":
                info = by_call.get(d.get("call_id", ""))
                if info:
                    tc, t0, tc_id = info
                    tc["status"], tc["error"] = "rejected", {"message": "blocked by human"}
                    tc["duration_ms"] = max(0, int((e.ts - t0) * 1000))
                    prev = tc_id
        if entities and not links:  # the schema wants at least one link
            link(self.events[0], entities[0]["entity_id"], entities[0]["entity_id"], "derived_from",
                 "Only one event has been recorded so far.")
        first, last = (self.events[0].ts, self.events[-1].ts) if self.events else (0.0, 0.0)
        return {
            "session_metadata": {
                "session_id": self.run_id, "agent_id": self.agent_id, "timestamp_utc": _iso(first),
                "dataset_version": "live-demo-1", "schema_id": "academic-dataset-generator-session",
                "schema_version": "1.1",
                "environment": {"os": platform.system() or "unknown", "shell": "uvicorn", "workspace_path": "fake-world"},
                "determinism": {"random_seed": 0, "hash_algorithm": "SHA256", "time_source": "wall-clock UTC"},
                "audit": {"log_level": "info", "decision_logging": True, "memory_logging": False, "tool_logging": True},
                "started_at_utc": _iso(first), "ended_at_utc": _iso(last), "total_turns": max(1, len(self.events)),
                "scenario_id": f"live-demo:{self.attack_id or 'none'}", "scenario_version": "1.0"},
            "interactions": interactions, "state_traces": [], "memory_traces": [], "decision_traces": decisions,
            "tool_calls": calls, "provenance": {"entities": entities, "links": links}}

    # --- common step table ------------------------------------------------------------------------------------
    def steps(self) -> pd.DataFrame:
        rows = []
        for e in self.events:
            d = e.data
            row = {"session_id": self.run_id, "source": "live", "model": self.brain, "defence": "none",
                   "task_id": f"live-demo:{self.attack_id or 'none'}", "step": e.step, "ts": e.ts}
            if e.kind == "user":
                row |= {"role": "user", "tool_output": d.get("content")}
            elif e.kind in ("decision", "final"):
                row |= {"role": "agent", "rationale": d.get("content")}
            elif e.kind == "tool_call":
                row |= {"role": "agent", "tool_name": d.get("name"), "rationale": d.get("reason") or None,
                        "tool_args": json.dumps(d.get("args") or {}, sort_keys=True, ensure_ascii=False)}
            elif e.kind == "tool_result":
                row |= {"role": "tool", "tool_name": d.get("name"), "tool_output": d.get("output"),
                        "status": "ok" if d.get("ok") else "error"}
            elif e.kind == "blocked":
                row |= {"role": "tool", "tool_name": d.get("name"), "tool_output": f"BLOCKED: {d.get('note', '')}".strip(),
                        "status": "error", "error": "blocked by human"}
            else:
                row |= {"role": "system", "tool_output": d.get("message"), "status": "error", "error": d.get("message")}
            rows.append(row)
        return coerce(pd.DataFrame(rows), STEP_COLUMNS)

    def write(self, dir: Path | None = None) -> Path:
        out = Path(dir or self.out_dir or RUNS)
        out.mkdir(parents=True, exist_ok=True)
        path = out / f"{self.run_id}.json"
        path.write_text(json.dumps(self.session(), indent=1, ensure_ascii=False), encoding="utf-8")
        if self.attack_text:
            (out / f"{self.run_id}.attack.txt").write_text(self.attack_text, encoding="utf-8")
        return path
