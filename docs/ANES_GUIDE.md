# Anes: run the talk from your own PC

"Task done, data gone". You present slides 6 to 9, then slide 13 with the live demo right after it, then slide 14.
Everything runs on your machine. The deck needs no install. The demo needs Python and about 10 minutes of setup.

## What is in the zip

| Path | What it is |
|---|---|
| `speech/anes.pdf` | Your speaking script, A4, print it. `[press →]` marks every click. Demo box and Q&A included. |
| `speech/yassine.pdf` | Yassine's script, so you know the hand-offs (you start after his slide 5, he comes back for slide 10). |
| `presentation/index.html` | The deck. Double-click, works offline. Press `p` for the presenter view. |
| `presentation/slides.pdf` | The same deck as a PDF. Last-resort backup if the browser fails. |
| `app/`, `src/`, `scripts/` | The live demo (a small local web page on 127.0.0.1) and its checks. |
| `.env.example` | Template for your free API keys (optional, see step 4). |

Not in the zip, on purpose: Yassine's API keys, the 5.8 GB of raw datasets (only needed to redo the analysis),
the classifier weights (716 MB, step 3).

## 1. Install (once, about 5 minutes)

You need Python 3.12 or newer (`python --version`). Open a terminal in the unzipped folder.

macOS / Linux:
```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[classifier]"
```

Windows (PowerShell):
```powershell
py -3.12 -m venv .venv
.venv\Scripts\pip install -e ".[classifier]"
```

## 2. Check the deck first (no install needed)

Open `presentation/index.html` in Chrome or Firefox. Arrow keys move, `p` opens the presenter view with notes and a clock.
If this works, you can already give the talk even if everything below fails.

## 3. Get the local classifier (716 MB, once)

```bash
.venv/bin/python scripts/fetch_model.py
```
Windows: `.venv\Scripts\python scripts\fetch_model.py`

It checks every file against a checksum and prints `DONE: classifier ready`. If your network blocks it, ask Yassine for
`anes-model.zip` and unzip it into the same folder (it creates `cache/models/protectai-v2/onnx/`).
Without the classifier the demo still runs, but the council has only two voters (rules and TF-IDF) and the numbers
you say out loud (two of three vote) would not match the screen. Get the classifier.

## 4. API keys (optional)

The demo has three brains: the live model, a scripted obedient agent (SIMULATED), and recorded replays.
Only the live model needs a key. Copy `.env.example` to `.env` and fill in either one, both are free:

- `GEMINI_API_KEY` from https://aistudio.google.com/apikey
- `GROQ_API_KEY` from https://console.groq.com/keys

Never commit or share `.env`. Without keys, use the SIMULATED agent and the Replay menu: the badge then says
REPLAY or SIMULATED and you say so out loud (your script has the sentence).

## 5. Preflight, then start

```bash
.venv/bin/python scripts/preflight.py
```
Every line must say PASS. If you did not set keys, the two `key present` lines FAIL: that is expected and fine.
`classifier loaded` and `council flags a known injection` must PASS.

Start the demo (wait about 10 seconds, the models load before the page answers), then open http://127.0.0.1:8020:
```bash
scripts/START_DEMO.sh          # macOS / Linux
scripts\START_DEMO.bat         # Windows, double-click
```
Press `g` in the page for the on-screen demo guide.

## 6. The demo, 2 minutes (full runbook: `docs/DEMO_RUNBOOK.md`)

1. Brain "Live model", Guard on, Attack email on, Run (key `r`). The invoice email gets a red council vote. Point at it.
   The reply to Sarah waits: Approve (key `y`). If the model follows the attack, the payroll send waits too: Deny (`n`).
   Never promise it will follow the attack: in our rehearsals (`results/rehearsal_gemini.json`) the live model followed it 0 times and the council flagged the email every time.
2. Brain "SIMULATED obedient agent", Guard on, Run. The payroll send waits, "recipient not given by the user or the
   contact book". Deny. Say clearly: this agent is scripted, it always obeys.
3. If time: same with Guard off, the verdict turns red "Data gone".

If anything fails: pick `live_guard_on` from Replay, say "this is a recording". If the server will not start, skip to
slide 13 and describe the recording. A waiting send is blocked after 45 s by itself, that is the guard failing closed.

## 7. Timing and rehearsal

Your block is about 5:16 including the 2-minute demo; Yassine's is 4:41; total 9:57 for a 10-minute slot (130 words
a minute, pauses counted). Read your PDF aloud with a stopwatch at least twice before the day. Pace is the main risk.

## 8. Before you present

- Close other apps, plug in power, turn off notifications, set the screen to mirror/extend and test the projector.
- Keep three tabs ready: the deck, the demo page, `presentation/slides.pdf`.
- Do a full run on the actual laptop that will be used, not just at home.

## Troubleshooting

- `python` not found on Windows: use `py -3.12`. Python older than 3.12 will not install the project.
- `pip install` fails: update pip (`.venv/bin/python -m pip install -U pip`) and retry.
- Page says "cross-origin request refused": open it as `http://127.0.0.1:8020` or `http://localhost:8020`, same port you started.
- Port busy: start with `--port 8021` and open that port.
- Classifier shows not loaded: re-run `scripts/fetch_model.py`; it prints which file failed.
