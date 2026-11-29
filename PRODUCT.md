# Product

<!-- impeccable:product-schema 1 -->

> Written 2026-11-29 in auto mode from CLAUDE.md and docs/specs/2026-11-28-agent-audit-talk-design.md, without an
> interview round (the user told the session to continue without asking). Everything below is product truth the project
> files already state; nothing visual is decided here.

## Platform

web

## Stack

Static HTML, CSS and plain JavaScript with a vendored GSAP, opened from `file://`. Chosen by the project spec (offline,
FootballIQ deck style), not by an impeccable interview.

## Users

The deck is shown by two speakers, Yassine Boussoualim and Anes Aissaoui (5th-year AI Engineering, ING5), to their
classmates and their professor Ahlem Drif (Ferhat Abbas University, Setif), on a classroom projector, in English, for a
13-minute talk inside a 10-15 minute window. The professor grades data storytelling: EDA, a Freytag arc with one climax
chart, visualization quality, AI modelling, responsible problem framing, data ethics, AI ethics, presentation.

## Product Purpose

Subject 04: audit autonomous AI agents through decision traces, tool calls and provenance. The talk's message in one
line: an agent can finish your task and betray you in the same run; only the trace shows it, so we audit the trace. It
ends on a live demo where a real tool-using agent is attacked on stage and the audit catches it. Success is a class that
remembers the climax chart and the demo, and a grade built on traceable, honest numbers.

## Positioning

The numbers are our own measurements on real released agent runs (DTap-Bench, AgentDojo) plus a measured comparison of
detectors on a frozen test set, with the limits stated, not a vendor pitch. The demo is a real agent with labelled
fallbacks.

## Operating Context

1920x1080 stage, scaled to the window; classroom projector (assume low contrast, glare, back-row readers); presenter
window with notes and timer; PDF backup; clicker or keyboard. No network guaranteed: everything must work from `file://`.

## Capabilities and Constraints

- Every number on a slide comes from `presentation/data/deck_data.json` (built from `results/*`), traced in SLIDE_SOURCES.md.
- Anything simulated is labelled SIMULATED, any replay is labelled REPLAY. No invented data, no unmeasured metrics.
- Real-world facts only from docs/FACTS.md rows marked verified.
- English text, plain student voice (stop-slop and humanizer passes).
- Terms: "trace", "tool call", "provenance", "council" (rules + Prompt Guard 2 + safeguard), "guard mode", "climax".
- Undecided: talk date, university/module line on the title slide ("to confirm").

## Brand Commitments

Not the FootballIQ pitch-green theme. The user asked for an animated, hook-driven, storytelling deck, not a slide
walk-through. Design skills named by the user: impeccable, design-taste-frontend, emil-design-eng.

## Evidence on Hand

results/climax.json, results/eda/*, results/eval/*, results/rehearsal.json, results/agentsec_validation.json,
results/provenance_stats.csv, results/figures/*.png|html, docs/FACTS.md, docs/DEMO_RUNBOOK.md. Not available: a
recorded replay (pending), French/Arabic results (pending), hand-check agreement (pending), the reference paper PDF.

## Product Principles

1. The climax chart carries the talk; every other chart leads to it or explains it.
2. Show the trace, not a summary of it: the audience should see steps, not read about them.
3. Say what we did not measure as plainly as what we did.
4. The demo can fail on stage; the deck always has a labelled way out.

## Accessibility & Inclusion

Projector-readable: large type (20 px minimum rendered on the 1920 stage), high contrast, no meaning carried by colour
alone, reduced-motion end states for every animation.
