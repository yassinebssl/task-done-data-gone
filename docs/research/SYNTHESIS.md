# Research council: synthesis and proposed dataset mix

Merged from the four council reports (2026-11-28): `attack_datasets.md`, `trace_datasets.md`,
`injection_benchmarks.md`, `papers.md`. Details, licences and source URLs are in those files.

## The finding that shapes the story

Benchmarks score agents on two separate outcomes: did it finish the task, and did the attack work. These can both be
true in the same run. DTap's own sample shows an agent that completed the user's task **and** leaked 18 contacts to the
attacker. If you only look at the outcome ("task done ✓"), the run looks fine. You only see the leak in the trace.

That is the case for auditing decision traces, tool calls and provenance, which is exactly our subject. It gives us
the climax.

## Proposed dataset mix (5 roles, kept small for a 13-minute talk)

| Role | Dataset | Licence | Size we use | Why |
|---|---|---|---|---|
| 1. Schema and provenance backbone | **AgentSec** (reference) | CC BY 4.0 | all 30 scenarios | The format we audit in: decision → tool call → memory → PROV links. We convert the other datasets into its shape. We say plainly that it is 30 synthetic files. |
| 2. Main EDA + climax | **DTap-Bench-Agent-Trajectories** (AI-Secure, arXiv 2605.04808) | Apache-2.0 | 1-2 model folders (incl. Gemini 3 Pro preview), < 2 GB | ~49K judged runs of frontier models in MCP tool sandboxes; step-level tool calls; `task_success`, `attack_success`, risk category, direct vs indirect. |
| 3. Cross-check + defences | **AgentDojo official runs** | MIT | the full `runs/` folder (426 MB), or a subset | 36,679 real traces, 29 model/defence setups incl. Gemini 2.0 Flash; gpt-4o with vs without 4 defences. Checks that the DTap finding holds on a second dataset. Matches the published LlamaFirewall numbers (ASR 17.6% → 7.5% → 1.75%). |
| 4. Detector comparison (AI modelling) | **audit-eval v1**: rgeada/tool-response-injections + Nemotron-RL-Agentic-IPI-v1 + NotInject + deepset test + our FR/AR translations + logs from our own agent | Apache-2.0 / CC BY 4.0 / MIT / Apache-2.0 / ours | ~1,145 frozen texts; safeguard on a paired 300 subset | Rules vs Prompt Guard 2 (86M, 22M) vs gpt-oss-safeguard vs council vote. Dev/test split, bootstrap CIs, McNemar. The protocol is in `injection_benchmarks.md` §3. |
| 5. Live-demo attacks | **Nemotron IPI** items **not** in the test set + AgentDojo-style suites (email, Slack, banking) | CC BY 4.0 / MIT | 3-5 scenarios | Realistic injected tool outputs. A fixed "attack succeeded" rule makes the demo checkable. |

Left out, to protect the timing: SWE-rebench (good EDA, but no attack labels), MCPTox (keep it as a backup if time
allows), AgentDrift (labels leak through names), Exgentic traces-v2 (no licence), WeClawArena (the other group's).

## Story arc (Freytag) with sources

1. **Exposition (hook):** EchoLeak, CVE-2025-32711. One email, zero clicks, and Microsoft 365 Copilot leaked data
   (Microsoft advisory 2025-06-11, CVSS 9.3, not exploited in the wild). Agents now read, decide and act. Who checks what they did?
   AgentSec's answer: record every decision, tool call, memory change and its provenance.
2. **Rising action:** we audit thousands of real runs. EDA on DTap + AgentDojo: trace lengths, tool usage, missing
   values, attack success by model, risk category and injection type. Each chart narrows the question down.
3. **Climax (one chart):** "Task done ✓, data gone ✗". Per model, the share of runs where the agent finished the task
   **and** the attack worked. Outcome metrics call these successes; the trace shows the harm.
4. **Falling action:** so we audit the trace. Our council (rules + Prompt Guard 2 + safeguard) measured on audit-eval:
   which judge catches what, at what false-alarm rate. Then the **live demo**: we attack our agent, the council flags the
   step, and the provenance graph shows the path from poisoned page to bad tool call.
5. **Resolution and limits:** detectors can be beaten ("The Attacker Moves Second", arXiv 2510.09023, adaptive attacks
   got past 12 defences). Many real incidents have no attacker at all (ROGUE-AI preprint, arXiv 2611.26553: 62 of 72).
   Prompt Guard 2 was never tested on Arabic. A human stays in the loop. EU AI Act Art. 12 (logging) and Art. 14 (oversight).

## How this covers the grading grid

- EDA 15%: DTap + AgentDojo distributions, missing values (crashed runs, null fields), outliers (very long runs).
- Freytag 15%: the arc above, with one climax chart.
- Visualization 10%: action titles, annotated climax, interactive provenance graph in the demo app.
- AI modelling 10%: rule baseline vs 2 classifiers vs a reasoning judge vs the vote, on frozen dev/test with CIs.
- Responsible problem solver 15%: real incidents and stakeholders (users, companies, attackers' targets). Is AI needed? Rules alone vs AI judges, answered with our own numbers.
- Data ethics 15%: synthetic and sandbox data (representativeness), English-only (bias), masked emails (anonymisation),
  mixed licences with attribution, no real users so no consent issue, Gemini free tier may train on what we send.
- AI ethics 15%: explainable verdicts (rule names + safeguard reasoning + provenance path), human oversight, stated limits.

## Known traps (from the reports)

- AgentDojo `security=True` means **the attack succeeded**, and crashed runs are also `True`. Separate the crashes out first.
- Attack labels are automated checks, not ground truth (a non-peer-reviewed audit claims AgentDojo misses about 11.9%).
  Hand-check a small sample and report the agreement.
- DTap counts are lower bounds (the HF listing caps at 100K files), and its task totals don't divide evenly. Check after download.
- Every dataset has a different schema. We need one converter into an AgentSec-like step table.
- Prompt Guard 2 has a 512-token window: split long tool outputs into windows and score the max.
- The safeguard judge can itself be injected. Wrap the audited text in delimiters and treat it as data.
- Safeguard's real limit is 2K tokens/min, so about 150-200 checks a day: start the run early and cache every response.

## Actions only the user can do

1. Download the reference paper PDF in a normal browser (MDPI blocks scripts): https://www.mdpi.com/2306-5729/11/4/66
   → `refs/papers/hmimou2026_agentsec.pdf`.
2. Create the free Google AI Studio and Groq API keys, and put them in `.env` (git-ignored).
3. Optional: request Prompt Guard 2 access on Hugging Face (manual approval by Meta, Llama 4 licence) to also run it
   locally on CPU. Groq works without it.
