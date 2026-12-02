# Story and speech: how the talk is built

Read this before drafting slides. The deck is a means; the talk is a story told by two people with one number at its centre.

## 1. Pick the one number first

Before any slide, write the sentence the audience should repeat tomorrow, and the single measurement that proves it.
The original talk's sentence: "agents that finish the task can still leak the data", measured as
*share of attacked runs where the task was done AND the attack worked*. Two properties made it a good climax metric:

- **It is an intersection of two things that are usually reported separately.** The reassuring half (tasks still get done, 67%)
  is shown first, in neutral grey. The harmful half is painted over it. The audience feels the turn.
- **It has a population, an n and an interval** (Wilson 95% for rates). A rate on a slide always carries n and the method.

Define the metric and any "best method" selection rule *before* looking at results (for a detector: highest catch rate among
those under a fixed false-alarm budget). Report both error types together. A tuned cut-off with the top recall but 17.7% false alarms
changed a headline late in the first attempt; a pre-registered rule prevents that.

## 2. The arc (Freytag), and what each act is for

| Act | Slides (15-slide, 10-min example) | Job |
|---|---|---|
| Cold open | title, one concrete case | Make the audience care in 60 seconds. One real case read as a chat, revealed line by line, ending on the twist. |
| Exposition | what the data is, what is recorded | Just enough vocabulary. One diagram of the recorded channels, one slide on the sources. |
| Rising action | "we opened them", everyone is affected, where it is worst | Each slide raises the stakes: overall rate with interval, then a heat map (who x what), same metric every time. |
| **Climax** | ONE chart | The intersection metric per group, built in steps: grey population, then the harmful part. Nothing else on the slide. |
| Falling action | explain it, can we catch it, what defences cost, live demo | Go back to the opening case and explain it with the method; then the countermeasure and its cost; then the demo. |
| Resolution | ethics and limits, what to do on Monday | Who gets hurt, what we can and cannot claim, three actions. End on the repeated sentence. |

Put the **title slide first**, then the cold open. (The original deck had it the other way round and the speakers corrected it.)
Return to the opening case at the start of the falling action; it closes the loop and shows the method working on something the audience already knows.

## 3. Slide anatomy

- The headline is the finding in a sentence (an action title), not the topic. Two lines maximum, the key phrase in the accent colour.
- One idea per slide. If a slide needs a second chart, it is two slides.
- A kicker line above the headline names the act and the sub-topic in small mono capitals.
- A source line at the bottom states n, interval and where the number comes from. Hover on marks shows exact values.
- Build steps (`data-step`) reveal the argument in the order it is spoken. The number of steps must match the number of `[→]` cues in that slide's speech.
- Do not print the same figure twice on one slide in different precision (66.8% and 67.0% sounded repetitive when spoken). Use one figure, or say "two thirds" for the second.
- Grade effort in proportion to the rubric: if substance is 95% of the grade, spend 95% of the effort on the analysis, the method and the ethics, and keep design to the part that makes the story legible.

## 4. Speech files

One template per speaker in `speech/templates/<speaker>.md`:

```
## Slide 6
Spoken text. [→] Text spoken after one key press.

## If you are asked
- **Likely question?** Short answer with the file the number comes from.
```

- `[→]` = press the next-step key once; a blank line = a pause. The build counts both for timing.
- Numbers are `{{keys}}` filled from `results/`. Never type a number by hand.
- Hand-offs are explicit: the last sentence of a speaker's block names the next speaker.
- Write for the ear: short sentences, concrete nouns, one idea per sentence, numbers said the way people say them ("a quarter", "two thirds", "67 percent"), no stacked qualifiers.
- Run the stop-slop and humanizer skills over all spoken text and slide text, then read it aloud. If a sentence cannot be said in one breath, split it.
- Every speaker gets an "If you are asked" list: the questions the professor or audience will really ask (is the demo real, how sure are you, what about privacy, why this comparison), each answered in two sentences with a file pointer.

## 5. Timing model

130 words a minute, plus 1.5 s at every `[→]` and 2 s at every slide change; a live demo is a fixed block (120 s) counted in the total.
`build.py` prints seconds per slide against a plan and warns when the talk is outside the slot +/- 0.5 min. Plan seconds per slide first
(the `TIMING` list), then write speech to fit, not the other way round. Rehearse each block aloud with a stopwatch at least twice; pace is the main risk.
After reordering slides, update `TIMING`, the `## Slide N` headings and the cue counts in every speech template.
