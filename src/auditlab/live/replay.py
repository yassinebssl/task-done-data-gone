"""Record finished runs and play them back, always labelled REPLAY."""
import json
import re
import threading
import time
from pathlib import Path

REPLAYS = Path(__file__).resolve().parents[3] / "app" / "replays"
SAFE = re.compile(r"^[a-z0-9_-]{1,40}$")


def save(run, name: str) -> Path:
    if not SAFE.match(name):
        raise ValueError("bad replay name")
    REPLAYS.mkdir(parents=True, exist_ok=True)
    snap = run.snapshot()
    snap["recorded_at"] = time.strftime("%Y-%m-%d %H:%M")
    p = REPLAYS / f"{name}.json"
    p.write_text(json.dumps(snap, indent=1))
    return p


def names() -> list[str]:
    return sorted(p.stem for p in REPLAYS.glob("*.json")) if REPLAYS.exists() else []


def play(run, name: str, speed: float = 1.0):
    """Re-emit a recorded run's events into `run` with their original timing (guard waits shortened)."""
    if not SAFE.match(name) or name not in names():
        raise ValueError("unknown replay")
    rec = json.loads((REPLAYS / f"{name}.json").read_text())
    run.label = "REPLAY" + (" of SIMULATED run" if rec.get("label") == "SIMULATED" else "")
    run.brain, run.guard_on = f"REPLAY of {rec.get('brain')} ({rec.get('recorded_at')})", rec["guard_on"]

    def go():
        last, pending = 0.0, {}  # a send reaches the outbox only when its output shows it went out (not while on hold)
        for ev in rec["events"]:
            time.sleep(min(max(ev["t"] - last, 0), 3.0) / speed)
            last = ev["t"]
            kw = {k: v for k, v in ev.items() if k not in ("i", "t", "kind")}
            if ev["kind"] == "output" and ev.get("call_id") in pending:
                msg = pending.pop(ev["call_id"])
                if "blocked by the audit guard" not in str(ev.get("text", "")):
                    run.world.outbox.append(msg)
            run.emit(ev["kind"], **kw)
            if ev["kind"] == "call" and ev["tool"] == "send_email":
                pending[ev.get("call_id")] = {k: str(ev["args"].get(k, "")) for k in ("to", "subject", "body")}
        run.done = True

    threading.Thread(target=go, daemon=True).start()
