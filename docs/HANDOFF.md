# Handoff (precompact) — rebuild from scratch, 2026-11-29

Read CLAUDE.md, docs/RESTART_PROMPT.md (rules), docs/DECISIONS.md. Do NOT read the old project (git history before
the rebuild, or ~/.local/share/Trash): the user forbids reusing it. Re-check every fact below with its command.

## Done and verified (proof command → result)
- Downloads: `scripts/download_all.sh` → AgentSec md5 OK, AgentDojo 36,679 json, DTap 65,902 judge files, 4 eval sets.
- AgentSec: `.venv/bin/python analysis/01_agentsec_validate.py` → plain jsonschema rejects 30/30, merged accepts 30/30.
- Convert: `analysis/02_convert.py` → data/processed/{dtap,agentdojo}_{sessions,steps}.parquet (16 DTap files skipped, logged).
- Eval set: `analysis/03_build_evalset.py` → test 1,255 (460 inj / 795 clean), sha256 c6699dbd…, frozen.
- Detectors: `analysis/04_eval_detectors.py` (~10 min, DeBERTa cached in cache/deberta_scores.json) →
  rules 37.4% / 0.4% FA, TF-IDF 80.2% / 8.2%, DeBERTa 58.3% / 26.4%, vote 2-of-3 72.8% / 3.5% = BEST (pre-registered rule).
- EDA + climax: `analysis/05_eda_climax.py` → 4,101 / 17,608 = 23.3% [22.7, 23.9], hidden 67%; AgentDojo 1,045 / 15,027 = 7.0%.
- Live demo: `python -m auditlab.live --port 8020` (preview name "demo"); tested live with Gemini; guard works.
- Tests: `.venv/bin/python -m pytest -q` → 12 passed.

## Also done (session end, 12:46)
- Provenance: argument-origin check flags 29.8% of successful attacks, 18.7% of attack-free runs (results/provenance.json).
- Rehearsal: Gemini 0/20 followed the attack, council flagged 20/20 (results/rehearsal_gemini.json); gpt-oss-20b 0/10.
- Demo: live brain + labelled SIMULATED obedient agent; replays live_guard_on, simulated_guard_on, simulated_guard_off.
  `scripts/preflight.py` → all PASS. Guard deny/approve flow checked in the browser.
- Deck: `presentation/build.py` → 14 slides, 86 traced facts, no MISSING, speech 12.5 min incl. demo;
  `presentation/export_pdf.py` → slides.pdf 14 pages. Tests 17 passed.
- Docs: SOURCES, DECISIONS, SECURITY_REVIEW (2 fixed), DEMO_RUNBOOK; analysis/story.ipynb; hand-check sheet.

## Left for the speakers
- Fill data/handcheck/sheet.md separately, then `analysis/07_handcheck.py score A.md B.md`.
- Three timed rehearsals out loud (one with Wi-Fi off, using REPLAY). Rotate API keys after the talk.
- Download the MDPI paper in a browser to refs/papers/ (optional).
- Decide whether to commit (git status shows all pre-rebuild files as deleted).
