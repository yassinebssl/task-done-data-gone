# Contributing

Thanks for helping. This is a small research project, so the bar is simple: keep every number traceable and every demo honest.

## Set up

```bash
python3 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m pytest -q        # 17 tests, about 10 seconds, no API keys or downloads needed
.venv/bin/python -m auditlab.live    # the demo on http://127.0.0.1:8020
```

## Good first contributions

Look for the [`good first issue`](https://github.com/yassinebssl/task-done-data-gone/labels/good%20first%20issue) label. Typical ones: a new injection pattern for `src/auditlab/rules.py` with a test, a clearer message in the demo, a docs fix.

## Rules of the project

- **Numbers come from `results/`,** never from memory. If you change an analysis step, rerun it and commit the new result file.
- **Free and local-first:** no paid service, no new CDN. Fonts and libraries are vendored.
- **Simulated stays labelled:** anything fake in the demo says SIMULATED or REPLAY.
- **Downloaded data is untrusted:** never execute code from a dataset. Read it as text.
- **Never commit secrets.** `.env` is git-ignored; use `.env.example` for new variable names.
- Add or update a test for behaviour you change. Run `pytest -q` before you open a pull request.

## Pull requests

1. Fork, branch from `main`, keep the change small and focused.
2. Describe what changed and how you checked it (a test, or a screenshot for the UI).
3. CI must pass. A maintainer reviews within a day (see [docs/MAINTAINING.md](docs/MAINTAINING.md)).

## Security

Do not open a public issue for a vulnerability: see [SECURITY.md](SECURITY.md).
