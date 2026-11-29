# Project: "Task done, data gone": auditing autonomous AI agents (Subject 04)

Two speakers: Yassine Boussoualim and Anes Aissaoui. ING5 AI Engineering, Data Visualization, Prof. Ahlem Drif.
10 to 15 min English talk with a live demo. Brief: `refs/course/brief.pdf` (slides 9, 10, grading grid on slide 32).
Full brief for this rebuild: `docs/RESTART_PROMPT.md` (rules section 2 are non-negotiable).

Hard rules (short): free only, English only, local-first. Numbers come from `results/` files, never memory.
SIMULATED / REPLAY labels where they apply. Downloads are untrusted: run Python with `-I`, never run their code.
No job over 5 min without a 3-item smoke test and an ETA. Check processes before saying something runs.

## Layout
`analysis/NN_*.py` numbered steps · `src/auditlab/` library · `tests/` · `results/` measured outputs ·
`app/` live demo (FastAPI + static page) · `presentation/` offline deck · `speech/` scripts · `docs/` sources, security, runbook.

## Status (one line per verified step, with the proof command)
- 2026-11-29 12:05 Rebuild from scratch decided by user. Do NOT read the old project (git history before the rebuild or the Trash).
- Data: `scripts/download_all.sh` (log runs/download.log) → AgentSec md5 OK, AgentDojo 36,679 runs, DTap 65,902 judge files.
- Step 1 `analysis/01_agentsec_validate.py` → plain jsonschema rejects 30/30, merged allOf accepts 30/30.
- Step 2 `analysis/02_convert.py` → parquet in data/processed (16 DTap files unreadable, logged in results/convert_report.json).
- Step 3 `analysis/03_build_evalset.py` → frozen test 1,255 texts, sha256 c6699dbd… (results/evalset_manifest.json).
- Step 4 `analysis/04_eval_detectors.py` → winner by pre-registered rule: 2-of-3 vote 72.8% caught / 3.5% false alarms.
- Step 5 `analysis/05_eda_climax.py` → climax 4,101 / 17,608 = 23.3% [22.7, 23.9], hidden 67%; AgentDojo 7.0%.
- Step 6 `analysis/06_provenance.py` → argument-origin check 29.8% of successful attacks vs 18.7% of attack-free runs; example in results/provenance_example.json.
- Step 7 `analysis/07_handcheck.py make` → data/handcheck/sheet.md (speakers fill, then `score A.md B.md`).
- Demo `python -m auditlab.live` (docs/DEMO_RUNBOOK.md, `scripts/preflight.py`); rehearsal `scripts/rehearse.py` (live models followed the attack 0 times).
- Deck `presentation/build.py` (fails on MISSING) → index.html, presenter.html, SLIDE_SOURCES.md, speech/*.md; PDF `presentation/export_pdf.py`.
- 2026-11-29 16:00 Flight-recorder palette on deck + app (international orange #ff4f00 = attacker/leak only, deep green #0e7a56 = blocked/kept, cool white sheet, no cream; text face Bricolage Grotesque). Talk timed by build.py: 477 s speech with pauses + 120 s demo = 10.0 min. App: answer-first title row (Ready/Recording/On hold/Data gone/Data kept), demo guide (key g); replay no longer shows a held send as sent (replay.py). taste lint 0 FAIL; impeccable detect: only the live REC dot (kept).
- Tests `.venv/bin/python -m pytest -q` → 17 passed. Security: docs/SECURITY_REVIEW.md (2 fixed).
