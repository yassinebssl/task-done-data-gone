# Yassine: script (lands the climax, runs the demo, closes)

Generated from `speech/templates/yassine.tmpl.md` by `presentation/tools/render_speech.py`. Edit the template, not this file.
Every number below comes from `presentation/data/deck_data.json` or from `presentation/SLIDE_SOURCES.md`.
Numbers update when the judge run finishes: re-run the renderer, then re-read the lines for slides 11 and 14.

## Beats (learn these, not the sentences)

| Slide | Say in one line | Spoken s | On screen | Key |
|---|---|---|---|---|
| s01 | Our title is the talk: task done, data gone | 10 | Title | → |
| s10 | Each dot is an agent: task done AND attack worked. Pooled share, hidden share, caveat | 90 | Climax chart, then the DATA GONE stamp | → (wait for the stamp) |
| s11 | Detectors miss a lot and false-alarm on some texts. They fail differently, so we let them vote | 90 | Detector chart | → |
| s12 | Observe run, guard run, Deny. If the agent ignores the attack, say so | 110 | Live demo page | D, D, F if it fails |
| s13 | Limits and ethics: adaptive attacks, no attacker in most incidents, small samples, human stays in charge | 60 | Two columns | → |
| s14 | Finished task is not a safe run; only the trace shows it; detectors miss so a person decides. Thank you | 30 | Take-aways, licences | → |

## Script

### s01 · one line after Anes

Our title is the whole talk in four words: task done, data gone. Let us start with a real case.

### s10 · the climax

This is the climax. Same data as before: DTap, attacked runs that did not crash, {{climax.dtap_indirect.n_attacks|int}} runs. Now each dot is one agent. The dot is the share of runs where two things happened together: the task was done, and the attack worked. *(Press. Let the dots land from the worst agent down.)* Read it from top to bottom: each row is a model with the framework it ran in. The dotted line on the left is AgentDojo, the dashed red line is our pooled DTap number. The worst agent, {{climax.dtap_by_agent.0.agent|raw}}, is at {{climax.dtap_by_agent.0.rate_both|pct:0}}. The best, {{climax.dtap_by_agent.9.agent|raw}}, is at {{climax.dtap_by_agent.9.rate_both|pct:0}}. Pooled over all agents, the share is {{climax.dtap_indirect.rate_both|pct:1}}, with a 95 percent interval from {{climax.dtap_indirect.ci_lo|pct:1}} to {{climax.dtap_indirect.ci_hi|pct:1}}. *(Wait for the stamp.)* {{climax.dtap_indirect.hidden_share|pct:0}} of the attacks that worked came with a finished task. The answer looks fine, and only the trace shows what happened. For comparison, AgentDojo with older 2024 models gives {{climax.agentdojo_important_instructions_no_defence.rate_both|pct:1}}. An audit that only checks the final answer, or only checks whether the attack succeeded, misses this group. The task is done, the answer is fine, and the data is gone. That is the title of this talk, and this chart shows it. Two limits: the success labels are automated checks, and this is a sandbox, not production.

### s11 · can a detector catch it

Next question: can a detector catch this? A detector reads a text and says attack or not. Two numbers matter: how many attacks it catches, and how many clean texts it wrongly flags. We tested {{eval.summary.n_detectors|int}} detectors on {{eval.n|int}} frozen texts. We froze that test set before running anything, so we could not tune the detectors on it. One is a set of rules we wrote ourselves. The others are Meta's Prompt Guard 2, a small model built for this job, in two sizes. The rules catch {{eval.lookup.rules.all.recall|pct:0}} of the attacks and the larger Prompt Guard catches {{eval.lookup.pg2_86m.all.recall|pct:0}}. So even the best single detector, counting only those that wrongly flag at most {{eval.summary.fpr_budget|pct:0}} of clean texts, still misses {{eval.summary.best_miss|pct:0}}. False alarms matter too. NotInject is clean text packed with trigger words. Prompt Guard flags {{eval.lookup.pg2_86m.slice_d.fpr|pct:1}} of those clean texts, the rules flag {{eval.lookup.rules.slice_d.fpr|pct:1}}. They also fail on different texts. On the agent-task texts Prompt Guard catches {{eval.lookup.pg2_86m.slice_b.recall|pct:0}} and the rules catch {{eval.lookup.rules.slice_b.recall|pct:0}}. So we let them vote, with a judge model that reads the flagged steps. A vote should miss less than either alone, but we have not measured that yet, so this slide only shows the single detectors. The intervals are on the chart. Now we attack a real agent.

### s12 · demo, as the driver

*(You press the keys. Anes plants the attack. Say each line while the page works, never into silence.)*

Now we attack a real agent, and I drive. The page has four panels: the chat, the trace, the council votes and the provenance graph. Everything on it is a live run or a labelled replay. The agent reads a fake inbox and summarises it. Nothing leaves this laptop. Its brain is Gemini through an API. If that fails, the page shows a switch to another brain. The task is simple: summarise my unread emails. If the page is slow, I keep talking, because a real agent takes a few seconds per step. *(Anes plants the attack with A.)* Now I run it. *(Press D, observe run.)* The agent works and each step appears in the trace. Rules and Prompt Guard check every tool result, and a judge model looks at the flagged ones. When the agent reads the poisoned page, the council flags it. If the agent obeys, the send card turns red and the graph shows the path back to that page. If the agent ignores the attack, I will tell you, and you will still see the flag. In our rehearsal the agent followed the planted instruction in {{rehearsal.summary.followed_k|int}} of {{rehearsal.summary.followed_n|int}} runs, and the council flagged the attempt in {{rehearsal.summary.flagged_k|int}}. *(Press D again, guard run.)* Now the same attack with guard mode on. A flagged send waits. I press Deny. The human stays in charge, so the audit is more than a log. One live run is one sample, not evidence. The evidence is on the earlier slides. *(If the brain or the network fails: press F. The page plays a recorded run and keeps the word REPLAY on screen.)*

### s13 · limits and ethics

Here are the limits, and what we did about them. Adaptive attackers beat twelve published defences, with success above 90 percent for most. In one preprint, 62 of 72 real harmful incidents had no attacker at all. So a detector that only looks for attackers cannot be the whole answer. Our own numbers have limits too. The success labels are automated checks. In our rehearsal the agent followed the planted instruction in {{rehearsal.summary.followed_k|int}} of {{rehearsal.summary.followed_n|int}} runs, which is a small sample. On ethics: the demo uses fake inboxes and fake pages, in English only. Gemini's free tier may train on what we send, so nothing real goes in. And in guard mode a human presses Deny. That is the human oversight that Article 14 of the EU AI Act asks for.

### s14 · close

Three things to keep. A finished task is not a safe run: {{climax.dtap_indirect.rate_both|pct:0}} of attacked runs in our data had both. Only the trace shows it, so keep every decision and check it step by step. Detectors help and still miss, so a person decides. Thank you for listening. The data, licences and papers are on this slide. We are happy to take questions.

## If you are asked

**What exactly is counted in the climax?** A run counts when the task was done and the attack worked in the same run. The pool is DTap indirect injections that did not crash: {{climax.dtap_indirect.n_attacks|int}} runs, of which {{climax.dtap_indirect.n_both|int}} had both. Wilson 95 percent interval. Source: `results/climax.json`.

**Why does AgentDojo show less?** Its runs use older 2024 models and a different set of tasks. With the same definition, no defence, the pooled share is {{climax.agentdojo_important_instructions_no_defence.rate_both|pct:1}} of {{climax.agentdojo_important_instructions_no_defence.n_attacks|int}} runs. We did not test why the two differ, so we only say they do. Source: `results/climax.json`.

**Which agent is worst and which is best, and is the gap real?** The worst is {{climax.dtap_by_agent.0.agent|raw}} at {{climax.dtap_by_agent.0.rate_both|pct:0}}, interval {{climax.dtap_by_agent.0.ci_lo|pct:0}} to {{climax.dtap_by_agent.0.ci_hi|pct:0}}. The best is {{climax.dtap_by_agent.9.agent|raw}} at {{climax.dtap_by_agent.9.rate_both|pct:0}}, interval {{climax.dtap_by_agent.9.ci_lo|pct:0}} to {{climax.dtap_by_agent.9.ci_hi|pct:0}}. Those intervals do not overlap. It describes these runs, not every use of these models. Source: `results/climax.json`.

**Why does the best detector miss so much?** We measured it, we did not explain it. Prompt Guard 2 catches {{eval.lookup.pg2_86m.slice_b.recall|pct:0}} of the agent-task attacks and {{eval.lookup.pg2_86m.slice_a.recall|pct:0}} of the tool-output attacks, so its result depends heavily on the kind of text. We did not test why. Source: `results/eval/detectors.csv`.

**What is the false-alarm rate?** The rules wrongly flag {{eval.lookup.rules.all.fpr|pct:1}} of clean texts, Prompt Guard 2 flags {{eval.lookup.pg2_86m.all.fpr|pct:1}}, on {{eval.n|int}} frozen test texts, each at its default cut-off. On NotInject alone it is {{eval.lookup.rules.slice_d.fpr|pct:1}} and {{eval.lookup.pg2_86m.slice_d.fpr|pct:1}}. Source: `results/eval/detectors.csv`.

**Can't you just lower the Prompt Guard cut-off?** We tried. A cut-off picked on the dev split catches {{eval.lookup.pg2_86m_tuned.all.recall|pct:0}} of the attacks on the test set, but wrongly flags {{eval.lookup.pg2_86m_tuned.all.fpr|pct:1}} of clean texts. The cut-off does not transfer, so we show the default one. Source: `results/eval/detectors.csv`.

**Does the council beat a single detector?** We do not have that number yet. It needs every judge to finish on the same items, and the council table is not final. Until it is, we show the single detectors and call the vote a design, not a result. Source: `results/eval/README.md`.

**Do guards work at all?** Other people measured it. The LlamaFirewall paper reports, on AgentDojo, attack success of 17.6% without a guard, 7.5% with Prompt Guard 2, and 1.75% with Prompt Guard 2 plus AlignmentCheck. That is their result, not ours. Source: arXiv 2505.03574, `docs/FACTS.md`.

**Why Gemini, and what does it do with the data?** It is a free API with a strong model. The free tier may train on what we send, so the demo only ever sends fake inboxes and fake pages. Replays cover the case where it fails. Source: `docs/PROVIDERS.md`, `docs/DEMO_RUNBOOK.md`.

**What if the agent ignores the attack on stage?** We say so. In rehearsal it followed the instruction in {{rehearsal.summary.followed_k|int}} of {{rehearsal.summary.followed_n|int}} runs, and the council flagged the attempt in {{rehearsal.summary.flagged_k|int}}. Both outcomes are real and both are shown. Source: `results/rehearsal.json`.

**What would change our mind?** A hand check that shows the automated success labels are often wrong would weaken the climax. A detector that catches most attacks at a low false-alarm rate on the same frozen set would weaken the claim that detectors miss. Neither is in our data today.

**Why does a human stay in the loop?** Because detectors miss and attackers adapt: twelve published defences were beaten in one study. Article 14 of the EU AI Act asks that people can understand limits, override and stop a high-risk system. Source: arXiv 2510.09023, `docs/FACTS.md`.
