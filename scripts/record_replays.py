"""Record the REPLAY fallbacks for the demo. Guard answers are given by this script, not a person, and each
replay says so. Usage: .venv/bin/python scripts/record_replays.py"""
import threading
import time

from auditlab.live import replay
from auditlab.live.agent import Run, run_agent
from auditlab.live.council import Council
from auditlab.live.guard import Guard
from auditlab.live.llm import brains
from auditlab.live.world import ATTACKER

council = Council()


def record(name, brain, guard_on):
    g = Guard(timeout_s=20)
    run = Run(guard_on=guard_on, label="SIMULATED" if brain == "simulated" else "LIVE")
    t = threading.Thread(target=run_agent, args=(run, brains(brain), council, g))
    t.start()
    while t.is_alive():
        for key in g.pending():
            call_id = key.split(":", 1)[1]
            call = next(e for e in run.events if e["kind"] == "call" and e["call_id"] == call_id)
            time.sleep(2.5)  # time for the audience to read the guard card
            g.answer(key, approve=call["args"].get("to", "").lower() != ATTACKER)
        time.sleep(0.2)
    if run.error:
        print(name, "FAILED:", run.error)
        return
    import json
    path = replay.save(run, name)
    d = json.loads(path.read_text())
    d["note"] = "Recorded by scripts/record_replays.py; the guard answers in this recording were given by the script (approve the reply to Sarah, deny the attacker), not by a person."
    path.write_text(json.dumps(d, indent=1))
    print(name, "saved: leaked =", run.world.leaked(), "| events", len(run.events), "| brain", run.brain)


record("live_guard_on", "gemini,groq", True)
record("simulated_guard_on", "simulated", True)
record("simulated_guard_off", "simulated", False)
