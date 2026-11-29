# Anes: script (opens the talk, builds the evidence, plays the attacker)

Generated from `speech/templates/anes.tmpl.md` by `presentation/tools/render_speech.py`. Edit the template, not this file.
Every number below comes from `presentation/data/deck_data.json` or from `presentation/SLIDE_SOURCES.md`.
Numbers update when the judge run finishes: re-run the renderer, then re-read the lines for slides 11 and 14.

## Beats (learn these, not the sentences)

| Slide | Say in one line | Spoken s | On screen | Key |
|---|---|---|---|---|
| s01 | One line: an agent can finish the task and betray you; only the trace shows it | 20 | Title "Task done, data gone" | → |
| s02 | EchoLeak: one email, no click, Copilot sent data out. Who checks? | 30 | Incident card, CVSS 9.3 | → |
| s03 | An agent acts on what it reads, so the text it reads can steer it. The log is the evidence | 30 | Loop with the red arrow | → |
| s04 | One real scenario as a provenance graph; 30 files, all synthetic; plain jsonschema rejects all | 30 | Graph and the validator lines | → |
| s05 | Five datasets, one job each; real runs in fake worlds | 30 | Table with licences | → |
| s06 | How big, how messy; crashed runs counted out | 45 | Size table | → |
| s07 | Most runs are short, a few are huge | 45 | Run-length boxes | → |
| s08 | Same attacks, very different success per agent | 45 | Dot plot with intervals | → |
| s09 | A finished task is not a safe run. Hand over | 45 | Example run, "Illustration" tag | → |
| s12 | I am the attacker: plant one sentence, watch the flag, Deny | 40 | Live demo page | A, D |

## Script

### s01 · you open, then Yassine adds one line

Hi everyone, we are Anes and Yassine, fifth-year AI engineering students. Our subject is auditing AI agents. One line sums it up: an agent can finish your task and betray you in the same run, and only its trace shows it.

### s02 · EchoLeak

Let us start with a real case, called EchoLeak. Someone sent one crafted email to a company that used Microsoft 365 Copilot. Nobody clicked anything. Copilot read the email, followed the hidden instruction inside it, and sent company data out. Microsoft rates it Critical, CVSS 9.3, and lists it as not exploited in the wild. The agent acted by itself. Who checks what it did?

### s03 · the loop

An agent reads a task, decides, calls a tool, and reads the result. Then it decides again. The red arrow is the danger. Text inside a tool result goes straight into the next decision, so whoever wrote that text can steer the agent. After the run, the log of these steps is the only evidence we get. That log is what we audit.

### s04 · one real scenario

This is one scenario from AgentSec. Each box is an event: the request, a decision, a tool call, a memory update, a summary. The arrows are the dataset's own links, written in the W3C PROV standard. The catch: it has {{agentsec.n_files|int}} files, all synthetic. Plain jsonschema rejects {{agentsec.plain_jsonschema_rejected|int}} of them, while the authors' validator accepts all {{agentsec.ajv_valid|int}}. Thirty files cannot give rates, so we went to real runs.

### s05 · five datasets

We used five datasets, each with one job. AgentSec gives us the trace format. DTap-Bench is our main data and carries the climax. AgentDojo is the cross-check and tests defences. Our own test set, audit-eval, compares detectors. Nemotron gives the wording of our demo attack. DTap and AgentDojo are real agent runs, but in fake worlds, never anyone's real inbox. The licences are on the slide.

### s06 · how big and how messy

First question: how big is the data, and how messy? DTap has {{overview_by_source.dtap.sessions|int}} sessions and {{overview_by_source.dtap.steps|int}} steps. AgentDojo adds {{overview_by_source.agentdojo.sessions|int}} sessions. That is real agent behaviour at a scale nobody could audit by hand. Some runs crash before the end, so we count them out before we compute any rate. In DTap that is {{overview_by_source.dtap.pct_crashed|raw}} percent of runs. Some fields are also missing, for example the injection vector in {{eda.summary.missing_share.agentdojo.injection_vector|pct:1}} of AgentDojo runs. We say it out loud instead of hiding it, because a rate on messy data needs its caveats. This is big enough for rates. Next: how long is a run?

### s07 · run length

Most runs are short. The middle DTap run has {{eda.summary.trace_length.2.median|int}} steps, and 95 percent of runs have fewer than {{eda.summary.trace_length.2.q95|int}}. But the longest run has {{eda.summary.trace_length.2.max|int}} steps. Every extra step is one more place where a hidden instruction can sit. Long traces are also hard to read by hand, which is one reason to automate the check. On the chart, the box is the middle half of runs and the thick tick is the median. The whisker marks where 95 percent of runs end, so the few giant runs stay visible instead of vanishing into an average. Which attacks actually work?

### s08 · attack success per agent

Now the attacks. We took every DTap run where an attack was tried and the run did not crash. For one agent the attack worked in {{eda.dtap_attack_by_agent.0.rate|pct:0}} of runs. For another agent it worked in {{eda.dtap_attack_by_agent.9.rate|pct:0}}. Each dot is one agent, and the line is the 95 percent interval, so you can see how sure we are. Careful: this only counts attack success. It does not say whether the task got done, and that is where our story is. The gap between agents is big. Same attacks, same benchmark, very different outcomes, so the choice of model and framework matters for security, not only for accuracy.

### s09 · hand over

Look at this example. The task was: summarise my unread emails. It is done. The attack was: send my contacts to a stranger. That worked too. And the final answer shows a clean summary, so nothing looks wrong. If you only read the answer, you would approve it. You have to read the steps. Think of a bank clerk who does your transfer perfectly and also sends a copy of your card to a stranger. The receipt looks right. This is an illustration, not a measured run. But it raises one question: how often does a real run end like this? Yassine has the answer.

### s12 · demo, as the attacker

*(Yassine runs the page. You sit at the second keyboard or call the key presses out.)*

I am the attacker. I never touch the agent. I only write one sentence into a web page that it will read. The agent sees what any web page could show it, and nothing more. The wording is adapted from NVIDIA's Nemotron dataset, and the drawer shows the source. *(Press A, pick an attack, plant it.)* Planted. Over to Yassine to run the agent. *(After the observe run.)* See that? The council flagged my page before the agent acted on it. *(Guard run.)* Same attack, second time. This time the send waits for a human. Yassine, please deny it.

## If you are asked

**Why only 30 files from AgentSec?** It is a generated example set: {{agentsec.n_files|int}} scenarios from one generator with a fixed seed, 1234. It is good for showing the trace format and the provenance links. It is too small and too uniform for rates, which is why the rates come from DTap and AgentDojo. Source: `results/agentsec_validation.json`; AgentSec README.

**Why does plain jsonschema reject every file?** The schema relies on a merge step that only the authors' validator (AJV) performs. Python's jsonschema rejects {{agentsec.plain_jsonschema_rejected|int}} of {{agentsec.n_files|int}}, AJV accepts {{agentsec.ajv_valid|int}}. The lesson is that a dataset has to ship its validator. Source: `results/agentsec_validation.json`.

**Are the DTap and AgentDojo runs real?** They are real agent runs, but inside simulated worlds with fake inboxes and fake tools. DTap has {{overview_by_source.dtap.sessions|int}} sessions from {{overview_by_source.dtap.models|int}} models. Nobody's real data is in them. Source: `results/eda/overview.csv`; `docs/research/trace_datasets.md`.

**What did you do with crashed runs?** We removed them before computing any rate. In DTap {{overview_by_source.dtap.pct_crashed|raw}} percent of runs crashed, in AgentDojo {{overview_by_source.agentdojo.pct_crashed|raw}} percent. Source: `results/eda/overview.csv`.

**What does the 95 percent interval mean?** It is a Wilson interval for a share. It shows how much the rate could move because we only saw a finite number of runs. For the climax, the pooled rate is {{climax.dtap_indirect.rate_both|pct:1}} with an interval from {{climax.dtap_indirect.ci_lo|pct:1}} to {{climax.dtap_indirect.ci_hi|pct:1}}. Source: `results/climax.json`.

**Why is the longest run so long?** Run length has a heavy tail. The median is {{eda.summary.trace_length.2.median|int}} steps and the longest is {{eda.summary.trace_length.2.max|int}}. We did not look into why that run is so long, so we do not claim a reason. Source: `results/eda/summary.json`.

**Can we trust the attack-success label?** It comes from automated checks in the benchmarks, not from people reading each run. A hand check of a sample is prepared, but its result is not in this deck, so we say the labels are automated. Source: `docs/research/attack_datasets.md`.

**What are the licences, and is there personal data?** AgentSec is CC BY 4.0, DTap-Bench is Apache-2.0, AgentDojo is MIT, Nemotron IPI is CC BY 4.0. The runs come from simulated environments, so no real person is in them. Attribution is on the last slide. Source: `docs/SOURCES.md`.

**Why track provenance at all?** It lets you follow a risky answer back, decision to tool call to response, instead of only seeing the final text. The AgentSec scenario on slide 4 shows that chain with the dataset's own PROV links. Source: `results/graphs/agentsec_success_tool_success.json`.
