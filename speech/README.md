# Task done, data gone: who says what

Audience: classmates and Prof. Ahlem Drif. They know models, train/test splits and metrics. They do not know agent security,
so every term gets one plain line the first time it appears. Target 13:00 in a 10:00 to 15:00 window, about 130 spoken words
a minute. The talk is English.

| Who | Role | Slides | Time | Script |
|---|---|---|---|---|
| **Anes Aissaoui** | Opens, builds the evidence, plays the attacker in the demo | 1 to 9, part of 12 | about 6:10 spoken (804 words) | [anes.md](anes.md) |
| **Yassine Boussoualim** | Lands the climax, drives the demo, closes | 1, 10 to 14 | about 6:40 spoken (860 words) | [yassine.md](yassine.md) |

The scripts are generated from `speech/templates/*.tmpl.md` by `.venv/bin/python presentation/tools/render_speech.py`, so every
number follows `presentation/data/deck_data.json`. Edit a template, re-run the renderer, then `.venv/bin/pytest -q tests/deck/test_speech.py`.

## The story in one breath
One crafted email made Copilot send data out (EchoLeak) → an agent acts on what it reads, so the log is the evidence →
a real trace is a chain of decision, tool call, result → five datasets with one job each → how big, how long, which attacks
work → **the climax: in many runs the task is done AND the attack worked, and the answer looks fine** → detectors catch some
and false-alarm on others → live demo: attack, flag, Deny → limits and ethics → three things to keep.

## Timing

| Block | Slides | Time | Speaker |
|---|---|---|---|
| Hook | 1, 2 | 1:00 | Anes (Yassine adds one line on slide 1) |
| The record | 3, 4, 5 | 1:30 | Anes |
| Rising action | 6, 7, 8, 9 | 3:00 | Anes |
| Climax | 10 | 1:30 | Yassine |
| Council | 11 | 1:30 | Yassine |
| Demo | 12 | 3:00 (about 2:30 spoken, the rest is the agent working) | Yassine drives, Anes attacks |
| Limits, ethics, close | 13, 14 | 1:30 | Yassine |

The presenter window (key **P** on the deck) shows the notes, the source row and a timer with these blocks. The timer turns amber
30 seconds before a block ends and red 15 seconds after.

## The two handovers (say them, then step aside)
- Anes to Yassine, end of slide 9: "How often does a real run end like this? Yassine has the answer."
- Yassine to Anes, in the demo: "I drive, Anes plays the attacker." Anes speaks only the lines marked in his script, then hands the keyboard back.

## Keys

`→ ←` step, `G` slide index, `P` presenter window, `N` notes strip on the main window (use it when the popup is blocked),
`F` demo fallback (plays the recorded REPLAY), `B` black screen, `T` restart the timer. On the demo page: `A` attacker drawer,
`D` next demo step, `G` guard mode, `F` replay, `R` reset.

## If you are running late

Presenter timer red at the start of slide 12: skip the second plant, run the guard run only (saves about 40 seconds).
Red at slide 13: say the two limits that matter (adaptive attackers, small samples) and go to slide 14.

## If the other speaker freezes
- Anes freezes before slide 9: Yassine says the beat line from the table, then carries on from the next slide.
- Yassine freezes in the climax: Anes reads the beat line (the pooled share and the DATA GONE stamp) and presses on.
- The demo fails: press **F**. The page plays a recorded run and keeps the word REPLAY, the date and the brain on screen. Say "this is a recording" first.

## Rehearsal plan

Three full timed run-throughs, standing, out loud, with the presenter window open. Run one with Wi-Fi off, so the replay
path is tested. A machine run-through only measures slide animation time, not speech, so a human clock is the real test.
Before each: `.venv/bin/python scripts/preflight.py` (and `--offline` for the Wi-Fi-free run).

| Run | Date | Wi-Fi | Anes (s1-9) | Yassine (s10-14) | Total | Demo worked | Notes |
|---|---|---|---|---|---|---|---|
| 1 | | on | | | | | |
| 2 | | on | | | | | |
| 3 | | off | | | | | |

## Machine run-through (2026-11-29)

`.venv/bin/python presentation/tools/machine_runthrough.py` pressed the right arrow through all 39 build steps of the 14 slides in
a real browser with the presenter window open: no script errors, notes filled in, 72.7 s in total. **This measures slide
animation only (each step waits 1.35 s), not speech.** The speech length comes from the word counts: 1,664 words at 130 words a
minute is 12:48, plus the demo's screen time. Only a human run with a clock tells you the real total.

## Still open (needs the two of you, not the deck)
- Fill and check `data/evalset/translations_todo.csv` (French and Arabic), then the FR/AR slice appears.
- Hand check of the success labels: fill your own copy of `data/handcheck/sheet.md`, then score it. Until then both scripts say the labels are automated.
- Download the reference paper PDF (MDPI blocks scripts) to `refs/papers/hmimou2026_agentsec.pdf`.
- A human timed rehearsal, and the presentation date.
