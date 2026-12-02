# Build pipeline, live demo and quality gates

## 1. Pipeline

```
data/raw (untrusted downloads)  ->  analysis/NN_*.py  ->  results/*.json   (measured, the only source of numbers)
                                                              |
src/slides.html + speech/templates/*.md  --{{keys}}-->  build.py  -->  index.html, presenter.html, data/*.js,
                                                                       SLIDE_SOURCES.md, speech/*.md
index.html --export_pdf.py--> slides.pdf      speech/*.md + slides.pdf --export_scripts--> speech/<speaker>.pdf (A4, printable)
```

- Numbered analysis scripts, each ends with a command that proves it (`python analysis/05_x.py` prints the headline number). One line per verified step in `CLAUDE.md` Status.
- `build.py` fails (exit 1) on any `MISSING` key. `SLIDE_SOURCES.md` is generated and lists every number with its file and field. A professor can audit any number in one lookup.
- `export_pdf.py` shoots every slide with headless Firefox on a fresh profile (`?still`) and joins them with Pillow; it checks page count equals slide count.
- Speaker PDFs (`references/examples/export_scripts_example.py`): one A4 script per speaker with `[press ->]` cues, one clock for the whole talk, hand-off lines, a demo box and the Q&A list. Print them.
- Rebuild order after any change: `build.py` -> speaker scripts -> `export_pdf.py`. Then hard-reload the browser tab.

## 2. Live demo (only if the brief asks for one)

- A **simulated world**: fake people, `.test` addresses, no real network or file access. Label it SIMULATED on screen.
- The live model is the *brain* only. Order: free-tier API model -> second free provider -> **recorded REPLAY**, each labelled. The demo must work with the Wi-Fi off.
- Keys come from a git-ignored `.env`, are never printed, and only fake data is ever sent (free tiers may train on inputs).
- Do not promise the model will fall for the attack. Rehearse (20 runs, record the result in `results/`), and add a *simulated obedient* agent so the point can still be shown; say plainly that it is scripted.
- A human-in-the-loop guard fails closed on timeout. One-screen page, keyboard keys for run/approve/deny, an on-screen guide (`g`), a `preflight.py` that prints PASS/FAIL per line, and a runbook (`docs/DEMO_RUNBOOK.md`) with the fallback ladder.
- Run the security pass (claude-security or the project's own review) on the demo app and on any code that reads attacker-controlled text; keep `docs/SECURITY_REVIEW.md` with what was reviewed, fixed and not covered.

## 3. Gates before saying "done"

Quote the command output for each; do not paraphrase from memory.

- [ ] `build.py` prints `OK: no MISSING values` and the talk length is within the slot +/- 0.5 min.
- [ ] Tests pass (`pytest -q`); regression tests exist for anything that parses untrusted text (400,000-character adversarial input).
- [ ] The climax numbers reproduce from a clean run of the analysis scripts.
- [ ] taste-skill lint: 0 FAIL. impeccable detect: only deliberate exceptions.
- [ ] Every slide and every build step looked at in a browser (screenshots), console clean, hard-reloaded.
- [ ] `slides.pdf` page count equals slide count; speaker PDFs read page by page.
- [ ] Offline test: Wi-Fi off, deck and demo (or its replay) still work.
- [ ] Two timed rehearsals aloud per speaker.
- [ ] README with a demo GIF, licence (MIT unless the brief says otherwise), third-party licences listed, no keys, no raw datasets in git.

## 4. Handing the talk to a co-presenter

A small zip: speaker PDFs, the offline deck (`index.html`, `presenter.html`, `src/`, `data/`, `vendor/`, `slides.pdf`) and a one-page guide. If they must run the demo
too: add the app, the library, `preflight.py`, a `fetch_model.py` that downloads model files and checks sha256, launchers for Windows and macOS/Linux, and `.env.example`.
Never put the `.env`, the raw datasets or a 700 MB model inside the main zip; ship the model as a separate optional file.
Test the kit in a clean directory with a fresh virtualenv before sending it.

## 5. Things that broke before (and the rule they created)

See `lessons.md`.
