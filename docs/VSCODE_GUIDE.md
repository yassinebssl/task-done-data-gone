# Running everything from VS Code

This guide gets the live demo, the deck, the speaker scripts and the tests running from VS Code on Linux, macOS or
Windows. Every step is also a ready-made task: **Terminal → Run Task…** lists them (`.vscode/tasks.json`).

## 0. What you need once

- **VS Code** with the **Python** extension (VS Code offers it when you open the folder: `.vscode/extensions.json`).
- **Python 3.12 or newer**. Check in a terminal: `python3 --version` (Windows: `py --version`).
- **Git**, to clone the repository.
- **Firefox**, only if you want to re-export `slides.pdf`.

## 1. Get the project

```bash
git clone https://github.com/yassinebssl/task-done-data-gone.git
```

Then in VS Code: **File → Open Folder…** and pick the `task-done-data-gone` folder (the folder itself, not a parent).

## 2. Install (one time, about 2 minutes)

Run the task **`1 · Setup: create .venv and install`**. It creates a private Python environment in `.venv/` and installs
the project with the classifier, analysis and test extras.

By hand, in the VS Code terminal (**Terminal → New Terminal**):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[classifier,analysis,dev]"
```

On Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -e ".[classifier,analysis,dev]"
```

Then tell VS Code to use it: **Ctrl+Shift+P → "Python: Select Interpreter"** → pick the one inside `.venv`.

### Optional: the local classifier (716 MB)

The demo's council has three voters: rules, TF-IDF and a local DeBERTa classifier. Without the model it runs with
rules and TF-IDF only and says so on screen. To get it, run the task **`2 · Setup: fetch the classifier model`**
(or `.venv/bin/python scripts/fetch_model.py`). Every file is checked against a sha256; a bad file is deleted.

### Optional: a live model

The demo works without any key (pick a **Replay** recording, or the **SIMULATED obedient agent**). For a real model,
copy `.env.example` to `.env` and paste a free key:

```
GEMINI_API_KEY=...
GROQ_API_KEY=...
```

`.env` is git-ignored and keys are never logged. Only the fake inbox's data is ever sent to the model.

## 3. Run the live demo

Run the task **`Demo: start (http://127.0.0.1:8020)`**, wait about 10 seconds (the classifier loads first), then open
<http://127.0.0.1:8020> in your browser.

- **R** runs the agent, **Y** approves a held send, **N** denies it, **G** opens the step-by-step demo guide.
- No network or no key: choose a recording in **Replay** (the page says REPLAY).
- Check everything before the talk with the task **`Demo: preflight check`**: every line should say PASS (key lines
  say FAIL if you have no key; that is fine if you use replays).
- To stop it: click the trash icon on its terminal panel, or press Ctrl+C in it.

To step through the server code instead: **Run and Debug (Ctrl+Shift+D) → "Demo (debug, port 8020)" → F5**.

## 4. Open the deck

The deck is a static page, so either works:

- **Double-click** `presentation/index.html` in your file manager (works offline), or
- run the task **`Deck: serve (http://127.0.0.1:8030)`** and open <http://127.0.0.1:8030>.

Keys: **→ / ←** move, **P** opens the presenter view (notes and clock) for a second screen, **F** full screen.

To run the demo and the deck at once: task **`Run demo + deck together`**.

## 5. After you change something

| You changed | Run the task | What it does |
|---|---|---|
| `presentation/src/*` (slides, styles, charts) | `Deck: build` | rebuilds `index.html`, the presenter view and the speeches; fails if a number is missing from `results/` |
| the deck, and want the PDF | `Deck: export slides.pdf (needs Firefox)` | renders 15 pages at 1920×1080 into `presentation/slides.pdf` |
| `speech/*.md` | `Speech: export speaker scripts (PDF)` | writes `speech/yassine.pdf` and `speech/anes.pdf` and prints the talk time |
| any Python code | `Tests` | runs the 17 tests |
| `app/static/*` (the demo page) | nothing | reload the browser tab (Ctrl+Shift+R) |

## 6. Rebuilding the analysis (optional, long)

The numbers on the slides come from files in `results/`, made by `analysis/01_*.py` to `analysis/09_*.py`. Those need
the raw datasets (several GB): `scripts/download_all.sh`, then run the scripts in order. You do not need this to give
the talk or run the demo.

## Troubleshooting

| Problem | Fix |
|---|---|
| `python3: command not found` (Windows) | use `py` instead, or install Python from python.org and tick "Add to PATH" |
| `Address already in use` on 8020 or 8030 | a previous run is still alive: close its terminal panel, or start on another port (`--port 8021`) |
| The page shows the old design | hard-refresh: Ctrl+Shift+R |
| "Classifier not loaded" on the demo | run the fetch-model task, then restart the demo |
| Preflight FAIL on a key line | add the key to `.env`, or use Replay / SIMULATED |
| `Deck: build` says MISSING | a `{{key}}` in the slides has no value in `results/`; the message names it |
| PowerShell refuses to run scripts | the tasks call `python.exe` directly, so this should not happen; if it does, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
