# Changelog

## 1.0.0 (2026-11-29)

First public release: the rebuilt project for the talk "Task done, data gone".

- **Analysis (steps 1 to 9):** AgentSec validation, conversion of DTap-Bench and AgentDojo, a frozen 1,255-text evaluation set, the detector comparison, the climax (23.3% of 17,608 attacked runs), the provenance audit and story data.
- **Live audit demo:** simulated inbox, three-detector council, provenance graph, human approval guard with fail-closed timeout, a demo guide (`g`), six recorded replays.
- **Deck:** 15 slides in story order, step builds, presenter view, PDF export, speeches timed to 10 minutes. Every number is filled from `results/`.
- **Flight-recorder look** shared by the deck, the demo and the figures.
- **Install:** `pip install -e .` then `python -m auditlab.live`; extras `classifier`, `analysis`, `dev`.
- **Tests:** 17 passing; CI on every push.
- **Fix:** replays no longer show a held send as sent.
