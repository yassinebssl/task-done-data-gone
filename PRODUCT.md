# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- **Audience in the room:** ING5 AI Engineering classmates and Prof. Ahlem Drif (Data Visualization course, Ferhat Abbas University, Setif), watching a projected talk in a classroom. The professor grades it against a fixed grid (EDA, Freytag narrative, visualization, AI modelling, responsible AI, data ethics, AI ethics, presentation).
- **Presenters:** Yassine Boussoualim and Anes Aissaoui, driving the deck from a laptop with the keyboard (presenter view on a second screen), and Anes running the live demo page.
- **Later readers:** visitors of the public GitHub repository and GitHub Pages copy of the deck.

## Product Purpose
A 10-minute, two-speaker English talk, "Task done, data gone", that shows autonomous AI agents can finish the user's task and leak data in the same run, measures how often, and demonstrates a live audit (detector council + human guard) catching it. Success: the audience leaves able to repeat the finding and the professor can trace every number to a results file.

## Positioning
The talk's one claim is an intersection nobody reports: runs where the task was done AND the attack worked (23.3% of 17,608 attacked runs, DTap-Bench; 67% of successful attacks came with a finished task). The live demo audits a real model's trace on stage, with recorded and simulated fallbacks labelled as such.

## Operating Context
- Projected 16:9 in a lit classroom, read from the back row; driven with arrow keys; presenter view with notes and clock.
- Must run offline (double-click `presentation/index.html`); the demo runs on 127.0.0.1.
- Speaker scripts (A4 PDFs) are generated from the same build and reference build-step counts.

## Capabilities and Constraints
- Stack in place: static HTML deck built by `presentation/build.py` from `src/slides.html`, `src/deck.css`, `src/deck.js`, `src/charts.js`; FastAPI demo with a static page in `app/static/`.
- Every number on a slide comes from `results/` through `{{keys}}`; the build fails on a missing value.
- Free only, English only, no external requests at show time (fonts and libraries vendored).
- Fixed for the redesign (user decision, 2026-12-02): slide order and content, the title and the Freytag story with its climax chart, and the number of build steps per slide (speech `[→]` cues and the 9:59 timing must still match).

## Brand Commitments
- Title "Task done, data gone"; subject "auditing autonomous AI agents".
- SIMULATED and REPLAY labels must stay visible wherever they apply.
- The previous flight-recorder look (near-black housing, international orange, condensed uppercase display, stamps and tape) was copied by another group: the new identity must not resemble it (user decision, 2026-12-02).

## Evidence on Hand
- Measured results in `results/` (climax, EDA, detector evaluation, provenance, rehearsal) and the slide-to-source table `presentation/SLIDE_SOURCES.md`.
- One real case (exhibit A) from DTap-Bench; demo world is synthetic (.test addresses) and labelled SIMULATED.
- No testimonials, users or deployment claims exist; none may be invented.

## Product Principles
1. The number is the hero: every visual choice serves reading one figure from the back row.
2. Traceable over impressive: sources, n and intervals stay on screen.
3. Calm motion that reveals the argument in speaking order; nothing moves for its own sake.
4. Honest labels: simulated and replayed material is always marked.

## Accessibility & Inclusion
Projector legibility: high contrast, large type (nothing under 22px on the 1920x1080 canvas), meaning never carried by colour alone, reduced-motion respected.
