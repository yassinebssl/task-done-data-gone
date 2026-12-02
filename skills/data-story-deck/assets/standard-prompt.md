# Standard prompt: "build my talk the way the Subject 04 deck was built"

Paste everything below into a fresh Claude Code session opened in your project folder. Fill the fields in [brackets] first; delete lines that do not apply.

---

You are helping me build a graded presentation. Start by reading the project, then follow the `data-story-deck` skill.

## 1. Who and what
- Topic and subject: [e.g. Subject 07, auditing recommender systems]
- Course, professor, university: [..]
- Speakers: [Name A], [Name B]. Language: [English only]. Slot: [10-15 min, plan 10:00, including a live demo / no demo].
- Brief and grading grid: [path to the PDF, e.g. refs/course/brief.pdf]. Substance is most of the grade; polish is small. Spend effort in that proportion.
- Data: [datasets, links, licences, or "find free ones"]. Constraints: [free only, no paid API, offline-capable, laptop without GPU].

## 2. Read before you build (in this order, say what you found in 10 lines)
1. `CLAUDE.md`, `README`, `docs/`, `results/`, `git log -5`, folder layout. Check `df -h`, the virtualenv and `node`.
2. The brief PDF and its grading grid. List the mandatory sections and map each to a slide or an analysis step.
3. If a previous deck exists, read it as a style reference only; re-derive every number.

## 3. Use these skills, in this order (if one is missing, tell me and continue by hand)
1. `data-story-deck`: the recipe and the working starter (`scripts/new_deck.py`). Read its `references/` before drafting.
2. `superpowers:brainstorming`, then `superpowers:writing-plans`, then `superpowers:executing-plans` (test-first for library code).
3. Design: `taste-skill` for art direction, `impeccable` for critique and polish, `emil-design-eng` only for motion.
4. Text: `stop-slop` and `humanizer` over every slide sentence and every speech line.
5. Safety: `claude-security` (or your own review) on the demo app and any parser of untrusted text.
6. Finish: `superpowers:verification-before-completion`.

## 4. What to produce
- Numbered analysis scripts and `results/*.json` (n, interval and validation method with every rate; selection rules fixed before looking at results).
- ONE climax chart that shows the intersection metric, built in steps (grey population first, the harmful part painted over it).
- A visual identity derived from the subject (one metaphor, one alert colour, one safe colour, one signature gesture). Not a generic template.
- Offline deck: `presentation/index.html`, `presenter.html` (notes, clock, next-slide preview), `slides.pdf`. Title slide first, then the cold open, Freytag arc, ethics and limits, "what to do".
- One speech file per speaker with `[→]` cues, hand-offs, an "If you are asked" list, numbers filled from `results/`, timed by `build.py` to the slot. Printable A4 speaker PDFs.
- If a live demo is required: simulated world, labelled SIMULATED / REPLAY, a recorded fallback, a preflight script and a runbook.
- `SLIDE_SOURCES.md` (every number with its file), README, short `CLAUDE.md` Status with one proof command per line.

## 5. Rules (non-negotiable)
- Numbers come from `results/` via `{{keys}}`; a missing value fails the build. Never use a number from memory.
- Free, English-only (or my language above), local-first. Downloads are untrusted data: run Python with `-I`, never execute their code, tell me name, source and size before downloading.
- No job over 5 minutes without a 3-item smoke test and an ETA. Check a process (`pgrep` plus the last log line) before saying it runs. Do not use `pkill -f` with a pattern from your own command.
- Ask before anything outward-facing or hard to undo (push, send, delete, spend). Ask one question only when blocked on a decision that is mine.
- Look at every slide and every build step in the browser (hard-reload first). Quote command output for every gate; say what you skipped.

## 6. Start
Do step 2 (read) now and show me: the one sentence the audience should repeat, your proposed climax metric, and a slide list with planned seconds per slide. Wait for my yes before analysis or design work.

---

### If a skill is not installed
Clone its repo into `refs/repos/` and read it as text only; do not run its scripts. Repos: impeccable (pbakaus/impeccable), taste-skill (Leonxlnx/taste-skill),
emil-design-eng (emilkowalski/skills), stop-slop (hardikpandya/stop-slop), humanizer (blader/humanizer), superpowers (obra/superpowers), security audit (cloudflare/security-audit-skill).
