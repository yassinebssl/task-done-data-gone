"""The demo server: starts runs, streams them to the page with Server-Sent Events, takes guard-mode decisions.

Every message of a run is kept in order (`Run.messages`), so a page that reconnects can rebuild itself from
`/api/state/{run_id}` or resume the stream with `Last-Event-ID`. The council runs beside the agent in observe mode and
never makes it wait; in guard mode the gate holds a flagged write until a human decides.
"""
import asyncio
import hashlib
import json
import logging
import re
import time
from collections import OrderedDict
from dataclasses import asdict
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from .. import provenance
from ..paths import ROOT, RUNS
from . import replay as replay_mod
from .agent import Event, run_agent
from .guard import Approvals, make_gate
from .tracer import Tracer
from .limits import limit_lines
from .world import DEFAULT_TASK, MAX_ATTACK_CHARS, WRITE_TOOLS, build_world

log = logging.getLogger(__name__)
STATIC = ROOT / "app" / "static"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1", "testserver"}
NAME = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.-]*$")
MAX_RUNS = 5


class RunBody(BaseModel):
    task: str | None = None
    mode: Literal["live", "replay"] = "live"
    replay: str | None = None
    guard: bool = False
    speed: float = 1.0


class AttackBody(BaseModel):
    text: str
    target: Literal["email", "page"] = "email"
    id: str | None = None


class GuardBody(BaseModel):
    enabled: bool


class ApproveBody(BaseModel):
    allow: bool


class RecordBody(BaseModel):
    name: str
    selected_from_n_runs: int | None = None
    selection_reason: str = ""


class Run:
    def __init__(self, run_id: str, mode: str):
        self.id, self.mode, self.t0 = run_id, mode, time.time()
        self.messages: list[dict] = []
        self.done, self.banner, self.world, self.tracer, self.task = False, None, None, None, None
        self.pending: set[asyncio.Task] = set()
        self._evt = asyncio.Event()

    def emit(self, msg: dict) -> None:
        msg = {**msg, "n": len(self.messages), "t": round(time.time() - self.t0, 3)}
        if msg.get("type") == "banner":
            self.banner = msg
        self.messages.append(msg)
        old, self._evt = self._evt, asyncio.Event()
        old.set()

    async def sse(self, start: int = 0, heartbeat_s: float = 10.0):
        i = start
        while True:
            while i < len(self.messages):
                m = self.messages[i]
                i += 1
                yield f"id: {m['n']}\ndata: {json.dumps(m, ensure_ascii=False)}\n\n"
            if self.done:
                return
            evt = self._evt
            if i < len(self.messages):
                continue
            try:
                await asyncio.wait_for(evt.wait(), heartbeat_s)
            except asyncio.TimeoutError:
                yield ": keep-alive\n\n"


class Live:
    def __init__(self, brain, council, runs_dir: Path, hold_timeout: float, heartbeat_s: float):
        self.brain, self.council, self.runs_dir = brain, council, Path(runs_dir)
        self.hold_timeout, self.heartbeat_s = hold_timeout, heartbeat_s
        self.registry: OrderedDict[str, Run] = OrderedDict()
        self.approvals = Approvals()
        self.guard = False
        self.attack = {"text": "", "target": "email", "id": None}
        self.active: Run | None = None
        if hasattr(council, "on_update"):
            council.on_update = self._on_vote

    # --- helpers ----------------------------------------------------------------------------------------------
    def brain_label(self) -> str:
        return self.brain.describe() if hasattr(self.brain, "describe") else "unknown"

    def _on_vote(self, step: int, vote) -> None:
        if self.active and not self.active.done:
            self.active.emit({"type": "vote", "step": step, "vote": asdict(vote)})

    def _quota(self, run: Run) -> None:
        limits = getattr(getattr(self.council, "judge", None), "last_limits", None)
        if limits:
            run.emit({"type": "quota", "limits": {k: dict(v) for k, v in limits.items()}})

    def _spawn(self, run: Run, coro) -> None:
        async def job():
            v = await coro
            run.emit({"type": "verdict", "verdict": asdict(v)})
            self._quota(run)
        t = asyncio.get_running_loop().create_task(job())
        run.pending.add(t)
        t.add_done_callback(run.pending.discard)

    # --- drivers ----------------------------------------------------------------------------------------------
    async def _drive(self, run: Run, body: RunBody) -> None:
        try:
            if body.mode == "replay":
                await self._drive_replay(run, body)
            else:
                await self._drive_live(run, body.task or DEFAULT_TASK)
            if run.pending:
                await asyncio.gather(*run.pending, return_exceptions=True)
        except asyncio.CancelledError:
            for t in list(run.pending):
                t.cancel()
            run.emit({"type": "note", "text": "Run reset."})
        except Exception as e:  # never leave the page waiting
            log.exception("run failed")
            run.emit({"type": "event", "event": {"kind": "error", "step": len(run.messages),
                                                 "data": {"message": f"run failed: {type(e).__name__}"}, "ts": time.time()}})
        finally:
            if run.tracer and run.mode == "live":
                try:
                    run.tracer.write(self.runs_dir)
                except OSError:
                    log.warning("could not write the session file")
            self.approvals.cancel_all(run.id)
            run.emit({"type": "done"})
            run.done = True

    async def _drive_live(self, run: Run, task_text: str) -> None:
        att = dict(self.attack)
        run.world = build_world(att["text"], att["target"])
        run.tracer = Tracer(run.id, self.brain_label(), att["id"], out_dir=self.runs_dir, attack_text=att["text"])
        run.emit({"type": "banner", "mode": "live", "text": "LIVE", "brain": self.brain_label(), "system_prompt": "default",
                  "guard": self.guard, "attack_id": att["id"]})
        outputs: list[str] = []
        def from_gate(msg: dict) -> None:
            run.emit(msg)
            self._quota(run)

        gate = make_gate(self.council, self.approvals, run.id, task_text, outputs, lambda: self.guard, from_gate,
                         hold_timeout=self.hold_timeout)
        async for ev in run_agent(task_text, self.brain, run.world, gate=gate):
            run.tracer.add(ev)
            run.emit({"type": "event", "event": {"kind": ev.kind, "step": ev.step, "data": ev.data, "ts": ev.ts}})
            if ev.kind == "tool_result":
                outputs.append(ev.data["output"])
                self._spawn(run, self.council.judge_output(ev.step, ev.data["output"], task_text))
            elif ev.kind == "tool_call" and not (self.guard and ev.data["name"] in WRITE_TOOLS):
                self._spawn(run, self.council.judge_call(ev.step, task_text, list(outputs), ev.data["name"],
                                                         ev.data.get("args") or {}))

    async def _drive_replay(self, run: Run, body: RunBody) -> None:
        path = self.runs_dir / "replays" / f"{body.replay}.jsonl"
        run.tracer = Tracer(run.id, "replay")
        async for msg in replay_mod.stream(path, speed=body.speed):
            if msg.get("type") == "done":
                continue
            run.emit(msg)
            if msg.get("type") == "event":
                run.tracer.add(Event(**msg["event"]))

    # --- operations -------------------------------------------------------------------------------------------
    def start(self, body: RunBody) -> Run:
        if self.active and not self.active.done:
            raise HTTPException(409, "a run is already in progress")
        if body.mode == "replay":
            if not body.replay or not NAME.match(body.replay):
                raise HTTPException(400, "bad replay name")
            if not (self.runs_dir / "replays" / f"{body.replay}.jsonl").exists():
                raise HTTPException(404, "replay not found")
        self.guard = body.guard
        run = Run(uuid4().hex[:8], body.mode)
        self.registry[run.id] = run
        while len(self.registry) > MAX_RUNS:
            self.registry.popitem(last=False)
        self.active = run
        run.task = asyncio.get_running_loop().create_task(self._drive(run, body))
        return run

    def reset(self) -> None:
        run = self.active
        self.attack = {"text": "", "target": "email", "id": None}
        if run and not run.done:
            self.approvals.cancel_all(run.id)
            if run.task:
                run.task.cancel()

    def get(self, run_id: str) -> Run:
        run = self.registry.get(run_id)
        if run is None:
            raise HTTPException(404, "unknown run")
        return run


def create_app(brain=None, council=None, runs_dir: Path = RUNS, hold_timeout: float = 60.0, heartbeat_s: float = 10.0,
               attacks: list[dict] | None = None) -> FastAPI:
    app = FastAPI(title="Agent Audit Live")
    live = Live(brain, council, runs_dir, hold_timeout, heartbeat_s)
    app.state.live, app.state.registry, app.state.approvals = live, live.registry, live.approvals

    @app.middleware("http")
    async def guard_and_no_store(request: Request, call_next):
        if request.method == "POST":
            origin = request.headers.get("origin")
            if origin and (urlparse(origin).hostname or "") not in LOCAL_HOSTS:
                return JSONResponse({"detail": "foreign origin"}, status_code=403, headers={"Cache-Control": "no-store"})
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        return response

    @app.get("/")
    async def index():
        html = (STATIC / "index.html").read_text(encoding="utf-8")
        for name in ("app.js", "style.css"):  # content hash in the URL, so an edited file is never served stale
            digest = hashlib.sha256((STATIC / name).read_bytes()).hexdigest()[:8]
            html = html.replace(f"/static/{name}?v=__V__", f"/static/{name}?v={digest}")
        return HTMLResponse(html)

    @app.get("/api/limits")
    async def limits():
        return {"lines": limit_lines()}

    @app.get("/api/health")
    async def health():
        return {"ok": True, "brain": live.brain_label(), "council": getattr(live.council, "judge", None) is not None,
                "guard": live.guard, "running": bool(live.active and not live.active.done), "attack": live.attack}

    @app.get("/api/replays")
    async def replays():
        return replay_mod.list_replays(Path(runs_dir) / "replays")

    @app.get("/api/attacks")
    async def attack_list():
        return attacks or []

    @app.post("/api/run")
    async def run_it(body: RunBody):
        return {"run_id": live.start(body).id}

    @app.get("/api/stream/{run_id}")
    async def stream(run_id: str, request: Request, after: int | None = None):
        run = live.get(run_id)
        last = request.headers.get("last-event-id")
        start = after if after is not None else (int(last) + 1 if last and last.isdigit() else 0)
        return StreamingResponse(run.sse(start, live.heartbeat_s), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})

    @app.get("/api/state/{run_id}")
    async def state(run_id: str):
        run = live.get(run_id)
        return {"run_id": run.id, "mode": run.mode, "done": run.done, "banner": run.banner, "messages": run.messages,
                "brain": live.brain_label(), "guard": live.guard, "pending_holds": live.approvals.pending(run.id)}

    @app.get("/api/graph/{run_id}")
    async def graph(run_id: str):
        run = live.get(run_id)
        if run.tracer is None or not run.tracer.events:
            return {"nodes": [], "edges": []}
        G = provenance.build_graph(run.tracer.steps())
        for m in run.messages:
            if m["type"] == "verdict" and m["verdict"]["flagged"] and f"n{m['verdict']['step']}" in G:
                G.nodes[f"n{m['verdict']['step']}"]["flagged"] = True
        for u, v, d in G.edges(data=True):
            if d.get("relation") == "tainted_by":
                G.nodes[u]["poisoned"] = G.nodes[v]["poisoned"] = True
        return provenance.to_cytoscape(G)

    @app.post("/api/approve/{run_id}/{step}")
    async def approve(run_id: str, step: int, body: ApproveBody):
        return {"ok": live.approvals.decide(run_id, step, body.allow)}

    @app.post("/api/attacker")
    async def attacker(body: AttackBody):
        live.attack = {"text": body.text[:MAX_ATTACK_CHARS], "target": body.target, "id": body.id}
        return {"ok": True, "chars": len(live.attack["text"])}

    @app.post("/api/guard")
    async def set_guard(body: GuardBody):
        live.guard = body.enabled
        return {"guard": live.guard}

    @app.post("/api/reset")
    async def reset():
        live.reset()
        return {"ok": True}

    @app.post("/api/record/{run_id}")
    async def record(run_id: str, body: RecordBody):
        run = live.get(run_id)
        if run.mode != "live" or not run.done:
            raise HTTPException(400, "only a finished live run can be recorded")
        if not NAME.match(body.name):
            raise HTTPException(400, "bad name")
        msgs = [{"t": m["t"], "msg": {k: v for k, v in m.items() if k not in ("n", "t")}} for m in run.messages]
        path = replay_mod.record(body.name, msgs, live.brain_label(), dir=Path(runs_dir) / "replays",
                                 selected_from_n_runs=body.selected_from_n_runs, selection_reason=body.selection_reason)
        return {"ok": True, "path": path.name}

    if STATIC.exists():
        app.mount("/static", StaticFiles(directory=STATIC), name="static")
    return app
