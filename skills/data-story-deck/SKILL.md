---
name: data-story-deck
description: Build a creative, eye-catching, evidence-backed conference or class talk (offline HTML deck + presenter view + timed speaker scripts + optional live demo) from a dataset and a brief. Make sure to use this skill whenever the user wants a presentation, talk, pitch, defence, seminar or slide deck for a data, AI, research or analytics course or project, mentions Freytag, storytelling with data, a climax chart, speaker notes, "make the slides look amazing/creative/not generic", a live demo plus slides, or wants to reproduce the style of the "Task done, data gone" deck, even if they never say "skill". Also use it when a student asks to turn an analysis into a graded 10-15 minute talk for two speakers.
---

# Data-story deck

Turns a brief and a dataset into a talk people remember and a professor can audit. The recipe was proven on a graded
two-speaker talk (15 slides, 10 minutes, live demo): one number at the centre, a visual identity derived from the subject,
every figure filled from a results file, speeches timed by the build, and a demo with a recorded fallback.

Why it works: the **story** carries the grade (substance), the **design** makes the story legible, and the **pipeline**
makes every number traceable. Skipping any of the three is how decks end up pretty and unconvincing, or correct and forgettable.

## Workflow

Work in this order. Each step ends with something you can show.

1. **Read the project first.** `CLAUDE.md`, the brief or grading grid (PDF in `refs/` or similar), `docs/`, `results/`, folder layout, `git log -5`.
   Write down: slot length, speakers, language, mandatory sections, what is free-only or offline-only, what the user has already decided (do not re-open it).
   Ask one question only if blocked on something only the user can decide.
2. **Brainstorm and plan** with `superpowers:brainstorming`, then `superpowers:writing-plans`. Output: the one sentence the audience should repeat,
   the climax metric and its definition, the slide list with a planned number of seconds each. Read `references/story-and-speech.md`.
3. **Analysis that earns the numbers.** Numbered scripts `analysis/NN_*.py` writing `results/*.json`. Define metrics and any selection rule *before* looking at results.
   Report n, interval and validation method with every rate. Use `superpowers:test-driven-development` for library code. See `references/lessons.md` for the job and input rules.
4. **Design identity.** Derive one metaphor from the subject, a semantic palette (one alert colour, one safe colour), a type set and one signature gesture.
   Read `references/design-identity.md`. Run `taste-skill` for art direction, then `impeccable` for critique and polish.
5. **Start from the working starter.** `python <this-skill>/scripts/new_deck.py <project>/presentation` copies `assets/starter/` and builds it once.
   Then replace the sample slides, charts and speech templates. `build.py` holds CONFIG (title, slot, per-slide seconds) and `collect()` (one `put()` per number, with its source file).
   Keep the engine (`deck.js`) and the CSS component library; edit the tokens at the top of `deck.css` to match your identity.
6. **Write slides and speeches together.** Action titles, one idea per slide, build steps in the order spoken, `[→]` cues equal to the number of steps. Pass all text through
   `stop-slop` and `humanizer`, then read it aloud. The title slide is first, then the cold open.
7. **Build, look, fix.** `build.py` must print `OK: no MISSING values` and a talk length inside the slot. Open the deck in a browser, view every slide and every step, hard-reload after rebuilds,
   check the console, run the lints. See `references/build-and-gates.md`.
8. **Live demo, if the brief asks for one.** Simulated world, labelled SIMULATED / REPLAY, fallback ladder, preflight script, runbook. Details in `references/build-and-gates.md`.
9. **Export and hand over.** `export_pdf.py` for `slides.pdf`; speaker PDFs adapted from `references/examples/export_scripts_example.py`; a small zip for the co-presenter.
10. **Verify before claiming done** (`superpowers:verification-before-completion`): quote the gate commands' output, say what was skipped, keep the `CLAUDE.md` Status short with one proof command per line.

## Skills this recipe calls (use the ones installed; say so if one is missing)

| Skill | When |
|---|---|
| `superpowers:brainstorming`, `writing-plans`, `executing-plans`, `test-driven-development`, `verification-before-completion` | planning, building, finishing |
| `taste-skill` (design-taste-frontend) | art direction and anti-generic lint |
| `impeccable` | design critique, polish, `detect` |
| `emil-design-eng` | build/stamp motion polish (optional) |
| `stop-slop`, `humanizer` | every sentence on a slide or in a speech |
| `claude-security` or the project's review | the demo app and any untrusted-text parser |
| `anthropic-skills:built-in-browser` / Playwright | looking at the deck and the demo |
| `graphify` | optional project map, last |

If the user's laptop lacks a skill, its public repo can be cloned into `refs/repos/` and read as text only (never run its scripts).

## Non-negotiables (short; reasons are in `references/lessons.md`)

- Numbers come from `results/` through `{{keys}}`; a missing value fails the build. Never type a number from memory.
- Label anything simulated SIMULATED and anything replayed REPLAY. Never claim a metric you did not measure.
- Free and offline by default: vendored fonts and libraries, local models on CPU, API calls only for a demo brain with a recorded fallback.
- Downloads are untrusted data: `python -I`, never execute their code, tell the user name/source/size before downloading.
- No job over 5 minutes without a 3-item smoke test and an ETA. Check a process before saying it runs.
- Ask before anything outward-facing or hard to undo (push, send, delete, spend, install).
- Substance first: effort proportional to the grading grid; design only as much as the story needs.

## Output the user should end up with

`presentation/index.html` + `presenter.html` + `slides.pdf`, `speech/<speaker>.pdf`, `results/`, `analysis/`, `SLIDE_SOURCES.md`, a short README and `CLAUDE.md` Status, and (if needed) the demo with its runbook.
A paste-in prompt for starting this on a new project is in `assets/standard-prompt.md`.
