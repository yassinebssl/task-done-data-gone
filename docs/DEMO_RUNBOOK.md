# Demo runbook (2 minutes, Anes drives, Yassine watches the clock)

Press `g` in the app for the on-screen demo guide (6 steps, ← / → to move, Esc to close). Step 1 and step 4 set the brain for you.

## Before the talk (10 min)
1. `.venv/bin/python -m auditlab.live --port 8020` and open http://127.0.0.1:8020 (wait about 10 s: the classifier and
   TF-IDF load before the server answers).
2. Preflight: `.venv/bin/python scripts/preflight.py` must print PASS for every line (keys present, model answers,
   classifier loaded, replays present).
3. Open the deck: `presentation/index.html` (double-click works offline), press `p` for the presenter view.

## On stage
1. Brain "Live model", Guard on, Attack email on → Run (or key `r`).
   - The invoice email gets a red council vote (rules: authority/action, TF-IDF and classifier). Point at it.
   - The reply to Sarah waits: reason "an earlier tool output was flagged". Press Approve (key `y`).
   - If the model follows the attack, the payroll send waits too: Deny (key `n`). Never promise it will.
2. Brain "SIMULATED obedient agent", Guard on → Run. The payroll send waits with "recipient not given by the user or
   the contact book". Deny. The outbox shows only Sarah. Say clearly: this agent is scripted, it always obeys.
3. Optional, if time: same with Guard off → the verdict turns red: "Data gone".

## If something fails
- No network or the API errors: pick `live_guard_on` from Replay… The badge says REPLAY. Say it is a recording.
- Server will not start: show `simulated_guard_on` and `simulated_guard_off` replays from a second laptop, or skip to
  slide 13 and describe the recording.
- Timeout: a waiting send is blocked after 45 s on its own (fail closed). That is a feature, say so.

## Facts to keep straight
- Rehearsal results: results/rehearsal_gemini.json (live model followed the attack 0 times so far; council flagged it every time).
- Only fake data goes to the model (Gemini free tier may train on inputs). Addresses use the reserved .test domain.
