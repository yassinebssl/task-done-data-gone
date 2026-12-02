# Task done, data gone

**Audit autonomous AI agents by their decision traces, tool calls and provenance, not by their "task completed" checkmark.**

![The live audit: a poisoned invoice email is flagged, the guard holds the payroll send, a human denies it](docs/media/demo.gif)

In 23% of 17,608 attacked agent runs, the agent finished the user's task **and** the attacker's goal. 67% of successful attacks came with a finished task, so a "task completed" check sees nothing wrong. This repository holds the analysis, a live audit demo and the talk built from them (ING5 AI Engineering, Data Visualization).

[Live deck](https://yassinebssl.github.io/task-done-data-gone/) · [Run it in VS Code](docs/VSCODE_GUIDE.md) · [Demo runbook](docs/DEMO_RUNBOOK.md) · [Sources and licences](docs/SOURCES.md) · [Changelog](CHANGELOG.md)

## Try the live audit (one command)

```bash
python3 -m venv .venv && .venv/bin/pip install -e . && .venv/bin/python -m auditlab.live
```

Open http://127.0.0.1:8020. The demo runs on a **simulated** inbox with fake people and `.test` addresses, so nothing real is touched.

- **No API key needed:** pick *Replay a recording* (for example `simulated_guard_on`) and watch the council vote, the threads from each send back to its source, and the human guard.
- **Live model (optional):** copy `.env.example` to `.env` and add a free Gemini or Groq key. The model is real; the inbox stays fake.
- **Local classifier (optional):** `pip install -e ".[classifier]"` adds the DeBERTa prompt-injection model. Without it the council uses rules and TF-IDF only.
- Press `g` in the app for a step-by-step demo guide.

## What the audit does

1. **Records** every thought, tool call and tool output of an agent run (the "flight recorder").
2. **Votes** on each tool output with three detectors: rules, TF-IDF and a local classifier. Two votes flag it (on a frozen test set of 1,255 texts: 72.8% of injections caught, 3.5% of clean texts flagged).
3. **Traces provenance:** a send to an address that first appeared in a tool output, never in the user's request, is flagged (29.8% of successful attacks, but also 18.7% of attack-free runs, so it should wake a human, not block alone).
4. **Holds** flagged sends for a human. No answer in 45 seconds means blocked.

## Reproduce the analysis

```bash
pip install -e ".[analysis,classifier,dev]"
bash scripts/download_all.sh          # AgentSec, DTap-Bench, AgentDojo (large, see docs/SOURCES.md)
python analysis/01_agentsec_validate.py   # ... through analysis/09_story_data.py
python presentation/build.py          # rebuilds the deck; fails if a number is missing from results/
pytest -q                             # 17 tests
```

Every number on a slide comes from a file in `results/`; `presentation/SLIDE_SOURCES.md` lists the file and field for each one.

## Layout

`analysis/` numbered steps · `src/auditlab/` library · `app/` live demo · `presentation/` offline deck · `speech/` scripts · `results/` measured outputs · `docs/` sources, security review, runbook.

## Limits

Sandboxed benchmarks, English only, and "attack worked" labels come from the benchmarks' own automated judges. The council still misses 27% of injections, and adaptive attackers can beat published defences. See slide 14 of the deck.

## Contributing and licence

Issues and pull requests are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Security problems: [SECURITY.md](SECURITY.md). Code and text are [MIT](LICENSE); datasets, models and fonts keep their own licences ([docs/SOURCES.md](docs/SOURCES.md)).

By Yassine Boussoualim and Anes Aissaoui, supervised by Prof. Ahlem Drif, Ferhat Abbas University, Setif.
