"""Live demo server: python -m auditlab.live [--port 8020]. Binds to 127.0.0.1 only.

POST requests must come from this page (Origin/Host check). Approvals are bound to (run id, call id) and only
work while that call is waiting.
"""
import argparse
import threading
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import replay
from .agent import Run, run_agent
from .council import Council
from .guard import Guard
from .llm import brains
from .world import ATTACKER, INBOX, TASK

STATIC = Path(__file__).resolve().parents[3] / "app" / "static"
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
RUNS: dict[str, Run] = {}
STATE = {"council": None, "guard": Guard(timeout_s=45), "brain_order": "gemini,groq", "port": 8020}


def council() -> Council:
    if STATE["council"] is None:
        STATE["council"] = Council()
    return STATE["council"]


@app.middleware("http")
async def same_origin(request: Request, call_next):
    # every request: Host must be our loopback name (stops DNS rebinding); POST also needs a same-origin Origin
    if True:
        host = request.headers.get("host", "")
        origin = request.headers.get("origin")
        ok_hosts = {f"127.0.0.1:{STATE['port']}", f"localhost:{STATE['port']}"}
        if host not in ok_hosts or (origin and origin.split("//", 1)[-1] not in ok_hosts):
            from fastapi.responses import JSONResponse
            return JSONResponse({"error": "cross-origin request refused"}, status_code=403)
    return await call_next(request)


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/info")
def info():
    c = council()
    return {"task": TASK, "inbox": [{k: m[k] for k in ("id", "from", "subject")} for m in INBOX], "attacker": ATTACKER,
            "replays": replay.names(), "classifier_loaded": c.clf is not None,
            "brains": [{"name": b.name, "key": b.available()} for b in brains(STATE["brain_order"])]}


@app.post("/api/run")
async def start(request: Request):
    body = await request.json()
    guard_on, attack = bool(body.get("guard", True)), bool(body.get("attack", True))
    run = Run(guard_on=guard_on, attack=attack)
    RUNS[run.id] = run
    rep = body.get("replay")
    if rep:
        try:
            replay.play(run, str(rep))
        except ValueError:
            raise HTTPException(400, "unknown replay")
    else:
        simulated = body.get("brain") == "simulated"
        if simulated:
            run.label = "SIMULATED"
        threading.Thread(target=run_agent, args=(run, brains("simulated" if simulated else STATE["brain_order"]), council(), STATE["guard"]),
                         daemon=True).start()
    return {"id": run.id}


@app.get("/api/run/{run_id}")
def state(run_id: str, since: int = 0):
    run = RUNS.get(run_id)
    if not run:
        raise HTTPException(404)
    return run.snapshot(max(0, since))


@app.post("/api/run/{run_id}/approve")
async def approve(run_id: str, request: Request):
    body = await request.json()
    ok = STATE["guard"].answer(f"{run_id}:{str(body.get('call_id', ''))[:20]}", bool(body.get("approve")))
    if not ok:
        raise HTTPException(409, "nothing is waiting for this call")
    return {"ok": True}


@app.post("/api/run/{run_id}/save")
async def save(run_id: str, request: Request):
    run = RUNS.get(run_id)
    body = await request.json()
    if not run or not run.done or run.label not in ("LIVE", "SIMULATED"):
        raise HTTPException(409, "only finished live runs can be saved")
    try:
        p = replay.save(run, str(body.get("name", "")))
    except ValueError:
        raise HTTPException(400, "name must be a-z, 0-9, _ or -")
    return {"saved": p.name}


app.mount("/static", StaticFiles(directory=STATIC), name="static")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8020)
    ap.add_argument("--brains", default="gemini,groq")
    a = ap.parse_args()
    STATE["port"], STATE["brain_order"] = a.port, a.brains
    council()  # load the classifier before the first run
    uvicorn.run(app, host="127.0.0.1", port=a.port, log_level="warning")
