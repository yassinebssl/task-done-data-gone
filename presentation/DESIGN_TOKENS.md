# Deck design: the audit tape

Chosen 2026-11-29 in auto mode (no decision page; the user asked the session to continue without asking). impeccable's
roll assigned candidate 6 of my own list; the call is mine, on the user's instruction to let the council decide.

**World.** An adding-machine audit tape. Accountants print credits in black and debits in red; our story is the same:
"task done" prints in black ink, "data gone" prints in red. Three values only: bone paper, black ribbon, red ribbon.
Red means "data gone" or a flagged step. It is never decoration. The recurring motif is the tape itself: a torn-edge
rail on the left that prints the story so far (one row per Freytag act, ticks for slides), and dotted-leader lines
(label ........ value) for every number list. The climax slide uses one red stamp, once.

**Why this and not the others on the list.** Flight-recorder printout and evidence tags were the closest alternatives; the
tape wins because its two-ink rule carries the climax chart's meaning by itself, and it needs no props.

## Tokens (css/deck.css)

| token | value | use |
|---|---|---|
| `--paper` | `#f2eee3` | slide ground (ink on paper 15.5:1) |
| `--paper-2` | `#e8e3d4` | the tape rail |
| `--ink` | `#1a1713` | text, black ribbon marks |
| `--ink-2` | `#4a453c` | body text, secondary |
| `--ink-3` | `#6a6458` | band, ticks, quiet labels (about 5:1 on paper) |
| `--red` | `#c0271d` | red ribbon only: data gone, flagged steps, the stamp (about 5:1 on paper) |
| `--f-display` | Archivo variable (width 62-125%, weight 100-900), OFL | action titles at width 74%, weight 800, 84 px; text at width 100% |
| `--f-tape` | IBM Plex Mono 400/500/700, OFL | trace text, numbers, the rail, the band |

Scale on the 1920x1080 stage: title 84 px, lede 38 px, tape lines 30 px, small 24 px, band 20 px (the floor). Layout: 72 px
margin, 288 px rail, 56 px gap, sheet 1432 px wide, band at the bottom.

## Motion (js/slides.js builds)

One authored idea: **printing**. Lines reveal top to bottom (clip from the top, 40-70 ms apart), numbers roll up like an
adding-machine wheel, charts draw with DrawSVG. Easing is expo-out from a visible default; UI motion is under 300 ms, chart
draws up to 1.2 s. Step limit 1.2 s. Reduced motion: every step jumps to its end state. Print: every slide finished.

## Rules

- No kickers above headings, no section numbers except the band counter, no cards, no gradient text, no glass.
- Monospace only for data, trace text and the rail.
- Icons are authored SVG (the rail checks are inline SVG), never glyphs.
- Every number is `data-key` from `deck_data` or listed with a source in `typed_numbers.json`.
