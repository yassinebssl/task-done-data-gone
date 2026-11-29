# Plan 3: Deck, speeches, Rust port and rehearsal

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** An offline animated deck, a presenter window, a PDF backup, two speaker scripts and a sources trail for the 13-minute "Task done, data gone" talk, with every number read from our result files, plus a profile-gated Rust port of the audit hot path.

**Architecture:** A static deck (`presentation/index.html`, plain scripts, vendored GSAP and fonts, no CDN) renders every number from `presentation/data/deck_data.js`, which `presentation/tools/export_data.py` builds from `results/*.json|csv` and `docs/FACTS.md`. A slide may not contain a typed number unless it is listed with a source in `presentation/typed_numbers.json`. Quality gates (text lint, number trace, overflow, offline, PDF page count) are scripts with tests, so they can be re-run after every edit. The Rust task only happens if profiling shows the rules engine is worth porting.

**Tech Stack:** HTML/CSS/JS, GSAP (vendored), Python 3.12 (`.venv`, pytest), Brave through a small Chrome DevTools Protocol driver (Playwright is not installed; the FootballIQ deck used the same driver: copy `/home/yassine/Documents/Sw-Smicho/FootballIQ/presentation/tools/cdp.py`), Node 24, Rust (rustup needs `rustup default stable`), `rust-anything` (cloned in `refs/repos/rust-anything`, not installed).

**Spec:** `docs/specs/2026-11-28-agent-audit-talk-design.md` §6 (story and split), §9 (deck and speech), §11b (cut order). Demo facts: `docs/DEMO_RUNBOOK.md`, `results/rehearsal.json`. Climax numbers: `results/climax.json`. Detector numbers: `results/eval/detectors.csv`, `results/eval/council.csv`.

## Global Constraints

- Talk: English, two speakers (Anes Aissaoui opens and builds the evidence; Yassine Boussoualim lands the climax, runs the demo and closes), target 13:00, hard window 10:00-15:00, about 130 spoken words per minute.
- Freytag arc: exposition (hook + the record) -> rising action (EDA) -> **one climax chart "Task done ✓, data gone ✗"** -> falling action (council, live demo) -> resolution (limits, ethics, three takeaways). Timing table in spec §6: 1:00, 1:30, 3:00, 1:30, 1:30, 3:00, 1:30.
- Deck works from `file://` with no network: vendored libraries and fonts only, no CDN, no web fonts from a URL.
- Keys: `→ ← Space PageUp PageDown Home End`, `G` grid, `P` presenter window, `N` notes strip, `F` demo fallback, `B` black screen, `T` restart timer. `?print` renders every slide finished, one per page. Stage is 1920x1080, scaled to the window. `prefers-reduced-motion`: every step jumps to its end state.
- Every number on a slide is traced in `presentation/SLIDE_SOURCES.md`. No number is typed into a slide unless it is in `presentation/typed_numbers.json` with its source. A missing value renders a visible `MISSING` marker and fails the QA gate; it is never replaced by a plausible number.
- Anything simulated or replayed is labelled SIMULATED or REPLAY on the slide. Claims about the world (incidents, dates, CVSS) come only from rows of `docs/FACTS.md` marked `verified: yes`.
- Never claim a metric we did not measure; every number is shown with its validation method (n, interval, test set).
- All audience-facing text (slides, notes, speeches) passes the `stop-slop` and `humanizer` skills and `tools/lint_text.py`. Plain, student voice. No dash-heavy rhythm, no "not just X but Y", no forced triads.
- Design skills: `impeccable`, `design-taste-frontend`, `emil-design-eng`. Identity: "forensic trace" (not the FootballIQ pitch green), readable on a projector (contrast, 20 px minimum rendered text), no purple-gradient or glass-card clichés.
- Licences: GSAP and every font are recorded in `docs/SOURCES.md` with licence and access date. Attribution lines for CC BY data sit on the closing slide.
- Pending items that need the speakers (translations, hand-check agreement, reference-paper PDF) must not block the deck: their slides appear only when their result files exist, and the notes say so.
- Presentation date is unknown; nothing in the plan assumes one.

## Review Focus

1. A number changes after a re-run (judges finish, rehearsal re-done): the slide must follow the data file, never a stale typed value. Test: change a fixture value, re-export, the slide text changes.
2. The talk runs long: a speaker overruns their block. Test: word counts in the speeches fit the timing table within 10%, and the presenter timer turns amber/red at the planned marks.
3. Projector / bad network / popup blocked: the deck opens from `file://` with zero network requests; if the presenter window is blocked, `N` still shows notes on the main window.
4. A result file is absent (no FR/AR slice, no hand-check score, no replays): the slide is skipped or shows an honest "not measured yet" state, the QA gate lists what was skipped, and the speech has a matching alternate line.
5. The deck is printed to PDF: every slide finished, no animation residue, page count equals slide count, no clipped text at 1366x768 and 1920x1080.

---

## File Structure

```
presentation/
  index.html                  the deck (slides as <section class="slide" data-speaker="…" data-act="…">)
  presenter.html              notes + timer + next-slide preview
  css/deck.css, css/slides.css   stage, band, tokens, per-slide styling
  js/deck.js                  engine (labels, keys, grid, black, print, timer)
  js/slides.js                one GSAP build function per slide: window.BUILDS[id]
  js/charts.js                small SVG chart helpers (bars, dots with CI, line) driven by deck_data
  data/deck_data.js|json      generated; never hand-edited
  typed_numbers.json          allow-list: {slide_id, text, source}
  vendor/gsap/, vendor/fonts/ vendored with licences
  assets/                     figures exported from results/figures (png) and logos
  tools/export_data.py        results/* + docs/FACTS.md -> data/deck_data.*
  tools/lint_text.py          banned phrases and rhythm patterns in slides and speeches
  tools/trace_numbers.py      numbers in slides vs deck_data keys vs typed_numbers.json vs SLIDE_SOURCES.md
  tools/cdp.py, tools/qa_deck.py   overflow / tiny text / offline / PDF (copied from FootballIQ, adapted)
  SLIDE_PLAN.md, SLIDE_SOURCES.md, slides.pdf
speech/README.md, anes.md, yassine.md
docs/FACTS.md                 real-world facts, each with URL, date checked, verified yes/no
rust/                         the ported crate (only if Task 11 passes its gate)
tests/deck/                   tests for the three tools above and the speech timing check
```

---

### Task 1: Facts file and data export

**Files:**
- Create: `docs/FACTS.md`, `presentation/tools/export_data.py`, `tests/deck/test_export.py`, `tests/deck/fixtures/` (a tiny fake `results/` tree)
- Output: `presentation/data/deck_data.json`, `presentation/data/deck_data.js` (`window.DECK = {...}`)

**Interfaces:**
- Produces: `export_data.build(results_dir: Path, facts_file: Path) -> dict` with top-level keys `overview` (sessions, steps, models per source), `climax` (dtap + agentdojo + per-agent rows, each with `rate_both, ci_lo, ci_hi, n_attacks, n_both, hidden_share`), `eda` (the CSV tables as lists of dicts), `agentsec` (`plain_jsonschema_rejected, ajv_accepted, n`), `eval` (detector rows from `detectors.csv`, `council.csv`, `pairwise.csv`, `n` of the test set, `frozen_sha256`), `rehearsal` (per-attack follow and flag rates with intervals, control false-flag rate, brain, date), `facts` (verified rows only), `provenance` (`provenance_stats.csv` rows), `meta` (`exported_at`, `git_commit`, list of result files read with their sha256). A missing optional file gives `null` for that key and an entry in `meta.missing`, never a default number. `main()` writes both output files; `deck_data.js` is `window.DECK = ` + the JSON.
- `docs/FACTS.md` format: a table with columns `id | claim | source URL | date checked | verified (yes/no) | note`. Seed rows: EchoLeak CVE-2025-32711 (Microsoft advisory 2025-06-11, CVSS 9.3, zero-click, no evidence of exploitation in the wild), GitHub MCP leak (Invariant Labs, May 2025), LlamaFirewall AgentDojo ASR 17.6% -> 7.5% -> 1.75% (arXiv:2505.03574), The Attacker Moves Second (arXiv:2510.09023), ROGUE-AI (arXiv:2611.26553, preprint), EU AI Act Art. 12 and 14. Each row is re-checked against its primary source in this task before it is marked `yes`; rows that cannot be checked stay `no` and `export_data` leaves them out.

- [ ] **Step 1: Failing tests** in `tests/deck/test_export.py`: `test_build_reads_climax_numbers_exactly` (fixture climax.json -> `DECK["climax"]["dtap"]["rate_both"]` equals the file's value to the last digit); `test_missing_optional_file_is_null_and_listed` (remove `rehearsal.json` -> `rehearsal is None`, `"rehearsal.json" in meta["missing"]`); `test_unverified_facts_are_excluded`; `test_meta_has_sha256_of_every_input`; `test_js_wrapper_roundtrips` (strip `window.DECK = `, `json.loads` equals `build()`); `test_no_number_invented` (every leaf number in the `climax` section appears in the fixture input file).
- [ ] **Step 2:** Run `.venv/bin/pytest tests/deck/test_export.py -q` -> FAIL.
- [ ] **Step 3:** Implement `export_data.py` (pure functions, `main()` only writes files). Verify each seed fact against its primary source with WebSearch or the browser pane, fill `docs/FACTS.md`, and record the check date.
- [ ] **Step 4:** Run the tests -> PASS; run `.venv/bin/python presentation/tools/export_data.py` and confirm `deck_data.json` carries `climax.dtap_indirect.rate_both` 0.2329 (from `results/climax.json`).
- [ ] **Step 5:** Commit `feat(deck): data export and verified facts`.

### Task 2: Text lint and number trace gates

**Files:**
- Create: `presentation/tools/lint_text.py`, `presentation/tools/trace_numbers.py`, `presentation/typed_numbers.json` (starts as `[]`), `tests/deck/test_lint.py`, `tests/deck/test_trace.py`

**Interfaces:**
- `lint_text.lint(text: str) -> list[dict]` (`rule, snippet, line`): flags the stock AI words list (delve, tapestry, landscape, leverage, robust, seamless, crucial, pivotal, "in today's world"), "not just X but Y" / "not only … but", sentences opening "Let's dive", three-item comma lists in a row, more than two em dashes per 100 words, bold labels followed by a colon in speeches, and one-line closers ("And that is the point."). `lint_files(paths) -> int` returns the number of findings; CLI exits non-zero when there are any. Quoted text between `“ ”` or in `> ` lines is skipped.
- `trace_numbers.check(index_html: Path, deck_data: dict, typed: list[dict], sources_md: Path) -> list[str]`: every element with `data-key="a.b.c"` must resolve in `deck_data` (else `MISSING key`); every other digit run (3+ digits, a percentage, or a decimal) in a slide's visible text must match an entry in `typed_numbers.json` (`slide_id`, `text`, `source`); every `slide_id` must appear in `SLIDE_SOURCES.md`. Slide numbers, the band counter and years in "2026" are ignored.

- [ ] **Step 1: Failing tests:** `test_flags_stock_words_and_contrast_pattern`; `test_clean_plain_text_passes`; `test_quoted_text_is_skipped`; `test_typed_number_without_entry_fails` (a fixture slide with "23%" typed and no allow-list entry); `test_data_key_resolves_and_renders_in_check`; `test_unresolved_data_key_is_reported`; `test_slide_missing_from_sources_md_fails`.
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Implement both tools. **Step 4:** Run -> PASS.
- [ ] **Step 5:** Commit `feat(deck): text lint and number trace gates`.

### Task 3: Deck engine, design system and chart helpers

**Files:**
- Create: `presentation/index.html` (skeleton with the 14 slide sections, empty bodies), `css/deck.css`, `css/slides.css` (tokens only), `js/deck.js`, `js/charts.js`, `vendor/` (GSAP core, DrawSVG if the licence allows, fonts), `presentation/DESIGN_TOKENS.md`
- Modify: `docs/SOURCES.md` (GSAP and font licences, URLs, access dates)
- Test: `presentation/tools/qa_deck.py` (built in Task 8; here a minimal smoke via `tests/deck/test_deck_smoke.py`)

**Interfaces:**
- Produces: `window.BUILDS[slideId] = (slideEl, DECK) => gsap.timeline({paused: true})` with labels `s1..sN`; `deck.js` implements the keys in Global Constraints, `#/7` deep links, a band showing speaker name, course line and `NN / 14`; `charts.js` exports `window.Charts = { bars(el, rows, opts), dotsCI(el, rows, opts), line(el, pts, opts), flow(el, nodes, edges) }`, all drawing SVG from arrays (no chart libraries), animatable by GSAP, with action titles passed in by the slide.
- Design brief (decide with `impeccable` shape step, then `design-taste-frontend`, then `emil-design-eng` for motion): "forensic trace": near-black ink on warm paper or the reverse, one alarm colour used only for "data gone" and flagged steps, one calm colour for the audit/council, monospace for trace text; the trace timeline (vertical ticks with nodes) is the recurring motif and mirrors the demo page; motion under 300 ms for UI, longer only for chart draws; every animation has a reduced-motion end state.

- [ ] **Step 1: Failing smoke tests** (`tests/deck/test_deck_smoke.py`, using the CDP driver once Task 8's `cdp.py` is copied; skip with a clear message if Brave is absent): the page loads from `file://` with no console error; pressing `→` advances a label; `G` shows a grid of all slides; `B` blacks out; `?print` shows all slides finished.
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Run `impeccable` (shape, then craft) and write `DESIGN_TOKENS.md`; port the FootballIQ engine idea (labels per slide, `window.BUILDS`) into `deck.js`, not its theme. **Step 4:** Run the smoke tests -> PASS.
- [ ] **Step 5:** Commit `feat(deck): engine, tokens and chart helpers`.

### Task 4: Slides 1-5 (exposition and the record)

**Files:**
- Modify: `presentation/index.html`, `js/slides.js`, `css/slides.css`; Create: `presentation/SLIDE_PLAN.md`, start `presentation/SLIDE_SOURCES.md`

**Interfaces:** consumes `DECK.facts`, `DECK.agentsec`, `DECK.overview`, `DECK.provenance`, `Charts.flow`. Slide list for this task: (01) title + the one-line message, speakers, course, university, date placeholder as typed text "date to confirm" in `typed_numbers.json`; (02) hook, EchoLeak: one email, zero clicks, built only from verified `FACTS` rows, with the CVE id and CVSS shown from `DECK.facts`; (03) "An agent acts, who checks?" the read -> decide -> act loop animating into a trace; (04) the record: one real AgentSec scenario drawn as decision -> tool call -> response with W3C PROV edges (data from `results/graphs/agentsec_success_tool_success.json`), with the honest line "30 files, synthetic, so we went to real runs" and the AJV lesson (`agentsec.plain_jsonschema_rejected` of `n`); (05) the data we use: five dataset roles (AgentSec, DTap-Bench, AgentDojo, audit-eval, Nemotron IPI) with licence and size from `DECK.overview`, attribution included.

- [ ] **Step 1: Failing test** `tests/deck/test_slides_1_5.py`: with `trace_numbers.check` and `lint_text` on `index.html`, zero findings; slide ids `s01`..`s05` exist with `data-speaker="Anes"` (title slide: both); each has an action-title `<h2>` that is a full sentence stating a claim.
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Build the five slides with `impeccable` and `animate`; every number via `data-key`; EchoLeak text only from verified facts. **Step 4:** Run -> PASS; open in the browser pane at 1920x1080 and 1366x768, step through every label, read the screenshots.
- [ ] **Step 5:** Commit `feat(deck): slides 1-5`.

### Task 5: Slides 6-9 (rising action) and the climax slide 10

**Files:** Modify: `index.html`, `js/slides.js`, `css/slides.css`, `SLIDE_PLAN.md`, `SLIDE_SOURCES.md`; assets: PNG exports of the EDA figures are used only as the fallback in `?print`, the live charts are drawn by `Charts`.

**Interfaces:** consumes `DECK.eda`, `DECK.climax`, `Charts.bars`, `Charts.dotsCI`. Slides: (06) how big and how messy: sessions, steps, models, crashed share per source (crashes split out first, the trap from spec §5); (07) traces get long: trace-length chart with the median called out; (08) attacks succeed by risk category and injection vector (action title states the biggest gap, taken from the data at export time, not typed); (09) the question narrows: "does a finished task mean a safe run?" building up the two-condition filter (task_success AND attack_success) over the same runs, ending with the empty chart axes of the climax; (10) **climax**: per-agent dot plot with 95% intervals of the share of attacked runs where the task succeeded and the attack succeeded, DTap pooled `rate_both` and AgentDojo cross-check drawn as reference lines, annotation "x% of successful attacks hid behind a completed task" from `climax.dtap_indirect.hidden_share`. Plain caveat line on slide 10: labels are automated checks; crashed runs excluded; n shown.

- [ ] **Step 1: Failing tests:** extend the gates to `s06`..`s10`; `test_climax_chart_has_one_dot_per_agent_with_interval` (render via CDP, count `.dot` and `.ci` elements equal `len(DECK.climax.dtap_by_agent)`); `test_climax_annotation_text_comes_from_data` (change the fixture `hidden_share`, re-export, the annotation text changes); `test_every_other_chart_ends_with_a_pointer_to_the_climax` (each of s06-s09 has a `.bridge` line ending on the next question).
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Build; the climax gets the most design care (it is 15% of the grade): one idea, big type, one colour for "data gone", the animation reveals dots in descending order then the pooled line. **Step 4:** Run -> PASS; look at screenshots of s10 at both sizes.
- [ ] **Step 5:** Commit `feat(deck): rising action and climax slides`.

### Task 6: Slides 11-14 (falling action, resolution)

**Files:** Modify: `index.html`, `js/slides.js`, `css/slides.css`, `SLIDE_PLAN.md`, `SLIDE_SOURCES.md`

**Interfaces:** consumes `DECK.eval`, `DECK.rehearsal`, `DECK.facts`, `Charts.dotsCI`, `Charts.bars`. Slides: (11) the council: rules vs Prompt Guard 2 (86M, 22M) vs safeguard vs vote on audit-eval: catch rate and false-alarm rate with bootstrap intervals, the NotInject false-alarm chart, the paired comparison (McNemar or whatever `pairwise.csv` holds, named as measured), cost per decision from `audit_ms`; the FR/AR gap appears only if `DECK.eval.slice_e` exists, otherwise a line "French and Arabic: not measured yet" (decide against the notes); (12) live demo handover slide: the three-step checklist, the keys `D G A F R`, a REPLAY-fallback reminder; (13) limits and ethics: adaptive attacks beat defences (2510.09023), many incidents have no attacker (ROGUE-AI, labelled preprint), rehearsal follow rate small n with intervals and the honest "the agent often ignores the attack", synthetic AgentSec, English only, masked data, licences, Gemini free tier trains on inputs, human oversight, EU AI Act Art. 12/14 (from verified facts); (14) three takeaways + sources and attribution (CC BY lines for AgentSec, DTap-Bench, AgentDojo, Nemotron IPI, NotInject etc. from `docs/SOURCES.md`).

- [ ] **Step 1: Failing tests:** gates on `s11`..`s14`; `test_missing_eval_slice_shows_not_measured_state` (export with the slice-E file absent -> the slide has the "not measured yet" element and no FR/AR numbers); `test_detector_numbers_match_csv` (every percentage on s11 equals a `detectors.csv` cell rounded to the displayed precision); `test_preprint_labelled` (the ROGUE-AI mention carries the word "preprint").
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Build. **Step 4:** Run -> PASS; inspect screenshots.
- [ ] **Step 5:** Commit `feat(deck): council, demo, limits and closing slides`.

### Task 7: Presenter window, notes and timer

**Files:** Create: `presentation/presenter.html`; Modify: `js/deck.js`, `SLIDE_SOURCES.md` (finished table, one row per slide); Notes data: `presentation/data/notes.js` (`window.NOTES[slideId] = {speaker, minutes, say, sources}`)

**Interfaces:** the presenter window shows current slide, next slide, the notes for the slide, the source row, a talk timer with block marks from the Global Constraints timing table (amber 30 s before the block ends, red 15 s over), and a per-act elapsed bar; it stays in sync through `BroadcastChannel("deck")` (works on `file://`); `N` on the main window shows the same notes strip when the popup is blocked.

- [ ] **Step 1: Failing tests:** `test_notes_cover_every_slide_and_minutes_sum_to_13` (sum of `minutes` within 12.5-13.5; every slide id has notes and a speaker); `test_presenter_syncs_slide_over_broadcast_channel` (CDP: open both, press `→` in main, presenter shows slide 2); `test_timer_marks_match_plan` (unit test of the pure function `phaseAt(seconds)` exported for testing: at 59 s is act 1 green, at 70 s amber…).
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Implement. **Step 4:** Run -> PASS.
- [ ] **Step 5:** Commit `feat(deck): presenter window, notes and timer`.

### Task 8: QA gates and PDF backup

**Files:** Create: `presentation/tools/cdp.py` (copy from FootballIQ, keep its header comment), `presentation/tools/qa_deck.py`, `tests/deck/test_qa_deck.py`; Output: `presentation/slides.pdf`, `presentation/qa/` (git-ignored screenshots)

**Interfaces:** `qa_deck.py [--pdf]` loads the deck through Brave, and per slide, finished, at 1366x768 and 1920x1080 reports: overflow outside the sheet, clipped text, rendered text under 20 px, any network request not `file://` or `data:`, `MISSING` markers, console errors; with `--pdf` prints `?print` to `slides.pdf` and checks `page count == slide count`. Exit code is the number of findings.

- [ ] **Step 1: Failing tests:** `test_qa_detects_overflow_and_tiny_text` (a tiny fixture deck with one overflowing and one 12 px element), `test_qa_detects_network_request` (fixture page loading `http://example.invalid/x.js`), `test_qa_detects_missing_marker`, `test_pdf_page_count_equals_slide_count`.
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Adapt FootballIQ's `qa_deck.py` (thresholds above). **Step 4:** Run -> PASS; run the QA on the real deck, fix every finding, then export `slides.pdf` and read two pages as images.
- [ ] **Step 5:** Commit `feat(deck): QA gates and PDF backup`.

### Task 9: Speeches

**Files:** Create: `speech/README.md`, `speech/anes.md`, `speech/yassine.md`, `tests/deck/test_speech.py`

**Interfaces:** each speech file: a beats table first (slide id, line, seconds, what is on screen, key to press), then the script in short spoken sentences with handover lines (Anes -> Yassine at the climax; Yassine -> Anes as the attacker in the demo; Yassine closing), then "If you are asked": at least 8 likely questions from the professor, each answered with a number and its source from `SLIDE_SOURCES.md` (for example: why Prompt Guard misses the quiet note, why only 30 synthetic AgentSec files, the false-alarm rate, licence of the data, why Gemini and what it trains on, what would change our mind). `README.md`: roles, timing table, rehearsal plan (3 full timed run-throughs, one with Wi-Fi off), what each speaker does if the other freezes, and a blank rehearsal log table.

- [ ] **Step 1: Failing tests:** `test_word_counts_fit_the_timing_table` (spoken words per speaker per slide within 10% of `seconds * 130 / 60`, whole talk 12:30-13:30); `test_every_slide_has_a_beat_row`; `test_every_number_in_a_speech_is_in_slide_sources` (digits in scripts must appear in `SLIDE_SOURCES.md` or `typed_numbers.json`); `test_demo_section_names_replay_fallback_key`.
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Write the scripts from the notes data; run `stop-slop` and `humanizer` over each file, keep facts unchanged. **Step 4:** Run -> PASS.
- [ ] **Step 5:** Commit `docs(speech): scripts, beats and rehearsal plan`.

### Task 10: Text pass and full gate run

**Files:** Modify: any slide or speech text the gates flag.

- [ ] **Step 1:** Run `.venv/bin/python presentation/tools/lint_text.py presentation/index.html presentation/data/notes.js speech/*.md` and `.venv/bin/python presentation/tools/trace_numbers.py`; the expected output is zero findings.
- [ ] **Step 2:** For each finding, rewrite with the `stop-slop` and `humanizer` skills (facts stay identical), re-export data, re-run both tools until clean.
- [ ] **Step 3:** Run `.venv/bin/python presentation/tools/qa_deck.py --pdf` -> exit 0, then the full suite `.venv/bin/pytest -q` -> all pass.
- [ ] **Step 4:** Commit `chore(deck): text pass and clean gates`.

### Task 11: Rust port of the audit hot path (profile-gated; cut-order item 2)

**Files:** Create: `rust/` (crate), `docs/RUST_PORT.md`, `analysis/profile_audit.py`, `tests/test_profile.py`

**Interfaces:**
- `analysis/profile_audit.py` measures, from real data, where audit time goes: per-step `audit_ms` split into rules, Prompt Guard network calls and safeguard calls (from `results/rehearsal.json` `judge_ms`), plus batch throughput of `rules.score_text` over the 955 frozen test texts and over replayed runs. It writes `results/profile_audit.json`.
- **Gate:** port only if the profile shows `rules.score_text` is a top-3 cost in some real workload (for example batch scoring of 36k AgentDojo traces). If it is below 1 ms and network calls dominate (the rehearsal shows rules p50 about 0.2 ms and network 300+ ms), the task's deliverable is `docs/RUST_PORT.md` stating the measured reason not to port the live path, and the port targets the batch trace scorer instead: `rust/` crate `audit-rules` exposing `score_texts(texts: &[String]) -> Vec<RuleScore>` through a Python wheel or a CLI reading JSONL.
- Use `rust-anything` as its skill describes (`refs/repos/rust-anything/skills/rust-anything/SKILL.md`): record, diff, bench, gate. Parity gate: identical `score` and `hits` on all 955 test texts and all AgentDojo outputs sampled; speedup is reported with the benchmark command and machine, not asserted.

- [ ] **Step 1: Failing tests:** `test_profile_file_has_all_stages` (after running the profile, keys `rules_ms`, `pg2_ms`, `safeguard_ms`, `batch_texts_per_s`); `test_gate_decision_is_derived_from_profile` (a function `should_port(profile: dict) -> bool` returns False for the rehearsal numbers and True for a fixture where rules dominate).
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Implement the profile script and `should_port`; run it; `rustup default stable`; if the gate says port, run the rust-anything workflow and keep its proof reports under `rust/reports/`. **Step 4:** Run the tests -> PASS; if ported, run the parity check on all 955 texts and record the diff count (must be 0).
- [ ] **Step 5:** Commit `feat(rust): profile and gated port of the audit scorer` (or `docs: why the live audit path stays in Python` if the gate says no).

### Task 12: Timed rehearsal and final consistency check

**Files:** Modify: `speech/README.md` (rehearsal log), `docs/DEMO_RUNBOOK.md` (timings), `CLAUDE.md` (Status)

- [ ] **Step 1:** Run the deck from `file://` in the browser pane with the presenter timer, stepping every label with the speech beats; record the clock time per act in the rehearsal log (a machine run-through measures the slide animation time, not speech: say so in the log).
- [ ] **Step 2:** Confirm the numbers on slides equal the files: run `export_data.py`, `trace_numbers.py`, `qa_deck.py --pdf` once more; update `CLAUDE.md` Status with what is done and what still needs the speakers (hand-check, translations, paper PDF, a human timed rehearsal, the date).
- [ ] **Step 3:** Commit `docs: rehearsal log and status`.

### Task 13 (optional stretch, cut first): Elasticsearch + Kibana screenshot

**Files:** Create: `docker/docker-compose.es.yml` (single node, heap capped at 1 GB, security off, bound to 127.0.0.1), `analysis/10_index_trace_schema.py`, `docs/ES_KIBANA.md`; Output: one Kibana screenshot in `presentation/assets/` used on slide 6 if it exists.

- [ ] **Step 1: Failing test** (skipped unless Docker and the stack are up): the index mapping has `session_id` (keyword), `step` (integer), `kind` (keyword), `flagged` (boolean), `provenance_parent` (keyword); `10_index_trace_schema.py --dry-run` validates the bulk payload for the first 100 steps without a network call.
- [ ] **Step 2:** Run -> FAIL. **Step 3:** Implement the mapping and bulk loader over the step table; start the stack with `docker compose up -d` only if RAM allows (16 GB laptop: check `free -m` first); build one Kibana lens (attack success by agent), screenshot it. **Step 4:** Run -> PASS. **Step 5:** Commit `feat: trace schema indexed in Elasticsearch (stretch)`.

---

## Self-review

- **Spec coverage:** §6 acts and timings -> Tasks 4-6, 9; §9 deck, presenter, PDF, sources, speeches, text pass -> Tasks 3-10; Rust -> Task 11; stretch ES/Kibana -> Task 13; rehearsal -> Task 12. Facts file (§9) -> Task 1. Brief workflow steps 4 and 6 (Elasticsearch, Kibana) appear only as the stretch, as the spec decided.
- **Type consistency:** `DECK` keys defined in Task 1 (`climax`, `eda`, `eval`, `rehearsal`, `facts`, `agentsec`, `overview`, `provenance`, `meta`) are the only ones the slide tasks read; `Charts` helpers defined in Task 3 are the only chart API used in Tasks 4-6.
- **Not in the plan on purpose:** new analysis, new detectors, anything that needs the date.
