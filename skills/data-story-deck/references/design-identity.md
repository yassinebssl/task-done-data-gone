# Design identity: one metaphor, a strict palette, one signature

The decks that look generic all share one trait: nothing in them came from the subject. Start from the subject.

## 1. Derive the identity from the subject (do this in writing, before any CSS)

1. **Find the object the subject is about** and treat the talk as an investigation of it. Original: AI agents leave a trace, like an aircraft's
   *flight recorder*, so the talk is the investigation of a black box.
2. **Borrow its real materials.** Flight recorders are painted international orange (#ff4f00) with black lettering. So: a near-black housing frames a cool
   white evidence sheet, and international orange is the colour of the finding.
3. **Make the navigation part of the metaphor.** The story arc is a recorder *tape* along the bottom: act labels, a tick per slide, a playhead, a mark at the climax.
4. **Choose one signature gesture** and use it sparingly: a rubber stamp for verdicts ("TASK COMPLETED") and the investigator's handwritten note with a hand-drawn circle.
5. **Write the identity as one paragraph at the top of `deck.css`** so every later decision can be checked against it.

If the subject suggests another object (a lab notebook, a ship's log, a subway map, a ledger, a weather chart), use that. Do not reuse the flight recorder for an unrelated talk.

## 2. Colour is meaning, not decoration

Tokens live in `:root` of `src/deck.css`. Keep the names semantic:

| Token | Meaning | Rule |
|---|---|---|
| `--alert`, `--alert-ink`, `--alert-soft` | the bad thing: the attacker, the leak, the finding | Used only for that. If everything is orange, nothing is. |
| `--safe`, `--safe-soft` | blocked, kept, approved | The only other colour with meaning. |
| greys | the neutral population, context | Chart baselines, secondary text. |
| `--housing`, `--paper`, `--ink` | frame, sheet, text | Cool white sheet; avoid warm cream, it reads as template. |

Pick the alert hue from the metaphor, then check text contrast on both housing and sheet (the `-ink` variant exists because the bright hue fails on white).
Never rely on colour alone: pair it with a label, a stamp or a position.

## 3. Type

A condensed uppercase display face for headlines (Big Shoulders), a grotesque for body (Bricolage Grotesque), a mono for metadata and numbers in tables
(JetBrains Mono), a handwriting face for annotations only (Nothing You Could Do). All four are free (OFL) and bundled in `assets/starter/vendor/fonts/`.
Swap the display face first if you want a different personality. Minimum 22px on the 1920x1080 canvas so the back row can read it.

## 4. Layout and motion rules

- Fixed 1920x1080 canvas scaled to the window; everything is positioned in canvas pixels.
- Two surfaces only: `.dark` (the housing, for the cold open, title, demo) and the light `.sheet` (evidence).
- Left-aligned text, generous margins, one focal element. No stacks of identical cards, no icon rows, no gradient blobs, no emoji, no centred everything.
- Builds appear on key press (`data-step`); counters count up to the number already in the text; stamps press in. Respect `prefers-reduced-motion`.
  `?still` renders every slide finished, which the PDF export uses.
- Charts are plain SVG built per step (`window.CHARTS[name] = (el, data) => ({steps, show(step, instant)})`). Axis text 22px minimum, direct labels, hover titles with n.
- No external requests: fonts and any library are vendored, so the deck works with the Wi-Fi off.

## 5. Skills to run, in this order

1. **taste-skill** (design-taste-frontend): art direction and the anti-slop house style. Use its inspector and `lint.mjs` on the deck; target 0 FAIL.
2. **impeccable**: critique and polish; run `impeccable detect` on the HTML/CSS and fix what it flags (in the original only the intentional live REC dot remained).
3. **emil-design-eng** / animate skills: only for build and stamp timing.
4. **stop-slop**, **humanizer**: every sentence on a slide or in a speech.

If a skill is not installed, say so and follow the rules in this file by hand; do not skip the visual check.

## 6. Verify visually, slide by slide

Open the deck in a browser, go through all slides and every build step, and look at each screenshot. Check: no overflow or clipped text, headlines on two lines at most,
alert colour only on the finding, the climax chart readable from the back of a room, console clean. Hash links (`index.html#7`) jump to a slide; browsers cache aggressively, so
hard-reload (or add `?v=<time>`) after every rebuild before judging.
