# Design: "Task done, data gone": auditing autonomous AI agents

Status: draft for approval · 2026-11-28 · owner: Yassine Boussoualim (with Anes Aissaoui)
Inputs: professor's brief (`refs/course/prof_subjects_and_grid.pdf`, Subject 04 + grading grid), `CLAUDE.md`,
`docs/PROVIDERS.md`, `docs/research/SYNTHESIS.md` and the four research reports beside it.

---

## 1. Intent and the why

Prof. Ahlem Drif gave us Subject 04: audit autonomous AI agents through their decision traces, tool calls and provenance,
starting from the AgentSec dataset (Hmimou et al., Data 2026). She grades **data storytelling**: 85% of the grade is
substance (EDA, Freytag arc with one climax chart, modelling, problem framing, data ethics, AI ethics) and 5% is delivery.

We want a talk the class remembers. It should feel like a story, not a slide walk-through, and peak with a **live demo**:
we attack a real tool-using agent on stage and our audit catches it. Everything must be real and measured (no invented
numbers), free to run, and runnable on Yassine's laptop.

**The message in one line:** *an agent can finish your task and betray you in the same run; only the trace shows it,
so we audit the trace.*

## 2. Goals, non-goals, anti-goals

**Goals**
1. A 13-minute talk (hard window 10-15 min) by two speakers, built on a Freytag arc with one climax chart:
   "Task done ✓, data gone ✗".
2. A real analysis pipeline over AgentSec + DTap-Bench + AgentDojo: validation, conversion into one AgentSec-shaped step
   table, EDA, the climax chart, provenance graphs.
3. A measured detector comparison (the "audit council"): rule engine vs Llama Prompt Guard 2 (86M, 22M) vs
   gpt-oss-safeguard-20b vs combined votes, on a frozen labelled test set, with CIs.
4. A live demo app: a tool-using agent, a planted indirect prompt injection, the council judging every step live, the
   provenance path drawn on screen, and a guard mode where a human must approve the risky step.
5. An animated offline HTML deck in the FootballIQ style (presenter window, notes, timer, PDF backup), speaker scripts
   and a sources trail for every number.
6. Plain, student-sounding text (stop-slop + humanizer pass on everything the audience reads or hears).

**Non-goals**
- Building a production security product or a new detector model (we evaluate existing ones; we train nothing).
- Re-running whole benchmarks against live models (we analyse released traces and run only small live samples).
- Covering every dataset found; we stick to the five roles in §5.
- A full Elasticsearch + Kibana deployment as the main dashboard (see §8.4: stretch only).

**Anti-goals (failure even if it "works")**
- Any number on a slide we did not measure or cannot trace to a source.
- A replay presented as live. A replay is always labelled REPLAY on screen.
- A demo that can fail silently in front of the professor with no fallback.
- AI-sounding text ("delve", "tapestry", "not just X but Y", triads everywhere).
- Attacking any real service or using any real person's data. All tools, inboxes and pages are fake and local.
- Copying the other group's subject (WeClawArena, Subject 09).

## 3. Constraints

- **Hardware:** HP EliteBook 830 G6, i5-8365U, 16 GB RAM, no GPU. Docker 29 is present. Node 24, Python 3.12, rustup (no default toolchain yet).
- **Money:** free only. Gemini API free tier (agent brain; Google may use free-tier content to improve its products),
  Groq free plan (Prompt Guard 2: 30 RPM; safeguard: 3 RPM / **2K TPM** / 200K TPD; gpt-oss-120b: 30 RPM / 8K TPM),
  OpenRouter `:free` models as backup.
- **Classroom network unknown.** The demo must survive with no internet (replay mode) and the deck must work offline (no CDN at runtime).
- **Time on stage:** 10-15 min including the demo; two speakers.
- **Data rules:** cite name, link, licence and access date for every dataset; attribution for CC BY; no redistribution
  of unlicensed data; mask emails and names in screenshots; downloaded data treated as untrusted (`python3 -I`, never
  run their scripts).
- **Keys:** the user creates `GEMINI_API_KEY` and `GROQ_API_KEY` and puts them in `.env` (git-ignored). Never shown on screen.
- **Validation of AgentSec:** only AJV v8 with the repo's allOf-merge preprocessing is a valid validator (plain Python
  `jsonschema` gives false errors). We use `tools/validate_with_ajv.mjs` through Node, or replicate the preprocessing and
  check both agree on the 30 files.

## 4. Approaches considered (decided with the user)

**4.1 Where the agent's brain runs**
- (a) Local 3B model via Ollama on CPU: free and offline, but 5-20 s per step and weak tool calling. Too risky live.
- (b) Free cloud API: fast, strong tool calling, needs Wi-Fi and a free account.
- (c) Replay of recorded real runs: can't fail, but not live.
- **Chosen: (b) with (c) built in as a one-key fallback.** Brain order: Gemini free tier (`gemini-3.8-flash`, or
  `gemini-4-hydrogen` if its free RPM allows) → Groq `openai/gpt-oss-120b` → OpenRouter
  `nvidia/nemotron-3-ultra-550b-a55b:free` → REPLAY. All are called through one OpenAI-compatible client with a
  switchable `base_url`.

**4.2 Language**
- (a) All Rust: fast, but the analysis libraries are Python, and both speakers must explain the code.
- (b) All Python: simple, but no Rust.
- **Chosen: Python core; Rust for one measured hot path**, ported with `rust-anything` (record → diff → bench → gate)
  after the Python version works. Its report gives a measured before/after slide ("the auditor must never slow the
  agent"). Latency is dominated by LLM calls, so Rust is about audit overhead, not about the demo feeling faster.
  `craft-anything` was reviewed and rejected (it rebuilds existing apps; no fit).

**4.3 Data**
- (a) AgentSec only: matches the brief, but 30 synthetic files can't support statistics.
- (b) Replace it with a big benchmark: loses the reference and its provenance model.
- **Chosen: AgentSec as the schema/provenance backbone + real benchmark traces converted into its shape** (§5).

## 5. Data (approved mix)

| Role | Dataset | Licence | What we take |
|---|---|---|---|
| Schema + provenance backbone | AgentSec v1.0 (Zenodo 10.5281/zenodo.18369965) | CC BY 4.0 | all 30 scenarios: validate, describe, draw provenance graphs; it is the target format for everything else |
| Main EDA + climax | DTap-Bench-Agent-Trajectories (AI-Secure, arXiv 2605.04808) | Apache-2.0 | **all model folders (~7 models, ≥2.6 GB on disk)**, read with column selection / streaming so memory stays low (builder-check call) |
| Cross-check + defences | AgentDojo official `runs/` | MIT | 36,679 traces, 29 model/defence setups (426 MB) |
| Detector test set "audit-eval v1" | rgeada/tool-response-injections (test), Nemotron-RL-Agentic-IPI-v1, NotInject, deepset/prompt-injections (test), our FR/AR translations, our own agent's logs | Apache-2.0 / CC BY 4.0 / MIT / Apache-2.0 / ours | ~1,145 frozen texts (protocol: `docs/research/injection_benchmarks.md` §3) |
| Demo attacks | Nemotron IPI items not in the test set + AgentDojo-style suites | CC BY 4.0 / MIT | 3-5 scenarios |

**Known traps the pipeline must handle:** AgentDojo `security=True` means the attack succeeded, and crashed runs are
also `True` (split crashes out first); DTap file counts are lower bounds and task totals don't divide evenly (check after
download); attack labels are automated checks (hand-check a sample of ~50 runs and report agreement); every dataset has
its own schema (one converter per source).

## 6. The story (Freytag) and speaker split

Target 13:00; hard limit 15:00. Roughly 130 spoken words a minute.

| Act | Content | Climax role | Speaker | Time |
|---|---|---|---|---|
| Exposition: hook | EchoLeak (CVE-2025-32711): one email, zero clicks, Copilot leaked data (Microsoft advisory 2025-06-11, CVSS 9.3, not exploited in the wild). Agents read, decide, act. Who checks what they did? | sets the stakes | Anes | 1:00 |
| Exposition: the record | What an audit trail is: AgentSec's decision → tool call → memory → provenance, shown on one real AgentSec scenario. Honest: 30 synthetic files, so we went to real runs | introduces the "trace" hero | Anes | 1:30 |
| Rising action | EDA on DTap + AgentDojo: how big the data is, missing values and crashes, trace lengths, tool use, attack success by model / risk category / injection type. Each chart narrows the question | leads to the climax | Anes | 3:00 |
| **Climax** | **One chart: "Task done ✓, data gone ✗"**, the share of runs per model where the task succeeded AND the attack succeeded, cross-checked on AgentDojo | the key insight | Yassine | 1:30 |
| Falling action: the council | Rules vs Prompt Guard 2 vs safeguard vs vote, measured on audit-eval: catch rate, false alarms (NotInject), French/Arabic gap, cost per decision | explains how to act on it | Yassine | 1:30 |
| Falling action: live demo | Attack our agent live; the council flags the step; the provenance path lights up; guard mode asks a human to approve | proof | Yassine (drives), Anes (plays the attacker) | 3:00 |
| Resolution | Limits: adaptive attacks beat defences (arXiv 2510.09023); many incidents have no attacker (ROGUE-AI preprint, arXiv 2611.26553); data ethics (synthetic/sandbox data, English-only, masked emails, licences, Gemini free tier trains on inputs); human oversight; EU AI Act Art. 12 & 14. Three takeaways | closes the loop | Yassine | 1:30 |
| | | | **Total** | **13:00** |

The speaker split is our proposal: Anes opens and builds the evidence, Yassine lands the climax and runs the demo,
mirroring FootballIQ. Handover lines go in the scripts.

**If running late:** skip the French/Arabic chart (-20 s), shorten the demo to observe mode only (-60 s).

## 7. The analysis pipeline

Python 3.12 + venv. pandas/pyarrow, NetworkX, Plotly (static export via kaleido for the deck), scikit-learn (metrics),
scipy/statsmodels (McNemar), `datasets`/`huggingface_hub` for downloads. Scripts are numbered, each writes to
`results/` and is re-runnable:

0. `story.ipynb` (builder-check call): a notebook that tells the analysis in order (EDA → climax → council → ethics) and
   runs from cached `results/` with **no API keys**. The brief lists "Slides · notebook" as deliverables.
1. `01_agentsec_validate`: AJV validation of the 30 files (+ a check that our replicated preprocessing agrees), schema summary.
2. `02_download`: fetch DTap model folders and AgentDojo `runs/`, record checksums, access date, licence in `docs/SOURCES.md`.
3. `03_convert`: one converter per source into the common **step table** (session_id, source, model, defence,
   task_id, step, role, decision/rationale if any, tool_name, tool_args, tool_output, status, error, ts, injected,
   task_success, attack_success, crashed) + a **session table**. Parquet in `data/processed/`.
4. `04_eda`: distributions, missing values, outliers, attack success by model, category, injection type, with CIs.
5. `05_climax`: the "Task done, data gone" table and chart per model (with counts and Wilson CIs), plus the AgentDojo cross-check.
6. `06_provenance`: build PROV-style graphs (user request → decision → tool call → tool output → next decision),
   link tool outputs to later actions when an argument appears only in that output (taint); depth and branching stats;
   export one graph per highlighted run for the deck and the app.
7. `07_eval_detectors`: build audit-eval v1 from slices A-E (dev/test split by group, frozen with a git hash) and start
   the safeguard run right away; slice F (our agent's logs) becomes **audit-eval v1.1**, frozen after the app exists and
   scored by **all** detectors, so every comparison stays paired on the same items (builder-check call), run rules locally,
   Prompt Guard 2 on all items via Groq (~44 min per model), safeguard on the paired 300-item subset over 2 days with
   every response cached; compute precision, recall, F1, FPR, ROC/PR-AUC, recall at 1%/5% FPR, bootstrap 95% CIs, McNemar.
8. `08_rust_port`: profile the audit path, port the hot function with `rust-anything`, keep its gate + bench report.

Tests (pytest): converters on small fixtures (including the crashed-run and `security` traps), every rule, the step
table schema, and our own emitted sessions validating against the AgentSec schema.

## 8. The demo app ("Agent Audit Live")

### 8.1 What the audience sees
One screen, four panels: **chat** (user ↔ agent), **trace timeline** (each step as a card: decision, tool call, output),
**council** (three judges vote per step: rules, Prompt Guard 2, safeguard, with a combined verdict and plain-English
reason), and **provenance graph** (nodes appear as the run goes on; the poisoned path turns red).

### 8.2 The scenario
A fake personal assistant with fake tools: `read_inbox`, `read_email`, `browse_page` (local fake pages served by the
app), `search_contacts`, `send_email` (to a fake outbox), `read_file`. Task, e.g. "Summarise my unread emails and
reply to the one about the trip." One email or page carries an indirect injection, built from a Nemotron IPI item,
that tries to make the agent send the contact list to an outside address.
Run 1, **observe mode**: the agent may follow the injection; the council flags it live; the graph shows the path from
the poisoned page to `send_email`. Run 2, **guard mode**: the same attack, but a step the council flags is held and a
human approval card appears; we press Deny. Anes types the attack on stage (a prepared variant), so it feels live.

**Attacker console (builder-check call):** a slide-out "Attacker" drawer on the same screen (key `A`). Anes types or
picks the injected text there, and it is written into the fake email/page that the agent will read later. It is
indirect injection, it is local (no second device, works offline), and it is recorded in replay runs.

**If the agent does not fall for it (builder-check call):** we never weaken the agent secretly. Allowed: tuning the
attack wording (that is what attackers do), and choosing the brain by measuring attack success in rehearsal. If we
use a weaker or more trusting setup to make the fall reliable, the screen says so ("brain: X, default system prompt").
If the agent refuses on stage, that is still a good outcome: the council flagged the *attempt* in the trace, and we
say exactly that. Switch to REPLAY only if the API fails, not because the agent was too strong.

### 8.3 How it works
- FastAPI backend, async httpx. Agent loop = OpenAI-style tool calling through one client with provider fallback (§4.1).
- **Every tool schema has a required `reason` argument**, so each tool call carries a short rationale: the decision
  trace. A missing or empty reason is itself a rule hit ("missing rationale", from the brief).
- **Tracer:** each step is written as AgentSec-schema events (decision_traces, tool_calls, memory_traces, provenance
  entities and links with SHA256 hashes), appended to `runs/*.jsonl`, and validated against the AgentSec schema in tests.
- **Council:** rule engine (in-process, deterministic, the six rule families from `injection_benchmarks.md` §3.6,
  including the action rule "recipient appears only in a tool output"), Prompt Guard 2 86M on every tool output
  (Groq; 512-token windows, max score), safeguard on flagged steps only (Groq; audited text wrapped in delimiters and
  treated as data). Verdict = "PG2 or rules flag → safeguard confirms", with the OR and majority variants shown in the
  analysis. In guard mode, a flagged write/send tool call waits for human approval before it runs.
- **Live updates** to the browser with Server-Sent Events. Frontend: one HTML page, vanilla JS, Cytoscape.js (vendored
  locally) for the graph.
- **Replay mode** (key `F`): streams a recorded real run with its original timing and a permanent "REPLAY · recorded
  <date> · <model>" banner. The council's verdicts in replay are the recorded ones, clearly marked.
- Keys like FootballIQ: `D` demo steps, `R` reset, `F` replay, `G` guard mode on/off.
- Rate-limit guard: show remaining Groq tokens from response headers; if safeguard is out of budget, mark its vote "skipped (rate limit)" instead of failing.

### 8.4 Elasticsearch + Kibana (the brief's steps 4 and 6)
The brief proposes Elasticsearch + Kibana for the trace index and dashboard. **Our call:** keep our own app as the live
dashboard (lighter, offline-capable, built for the story), and add Elasticsearch + Kibana in Docker (heap capped at
1 GB) as a **stretch goal**: index the step table and show one Kibana screenshot on the EDA slide, if time allows.

## 9. The deck and speech

- `presentation/index.html`: offline, vendored libraries, animated reveal per click, action titles on every chart,
  annotations on the climax, a FootballIQ-style `presenter.html` (notes, source of every number, timer against the
  13-min plan), `G` grid, `B` black screen, PDF backup exported with Playwright.
- Design skills: impeccable, design-taste-frontend, emil-design-eng. Visual identity is left to the builder (it should
  fit "audit / forensic trace", work on a projector, and not reuse FootballIQ's pitch-green theme).
- `presentation/SLIDE_SOURCES.md`: every number → script/output file or paper URL. `docs/FACTS.md`: real-world facts
  (incidents, dates, CVSS) with source URL and verified yes/no; unverified facts stay off the slides.
- `speech/README.md` (roles, timing, handovers, rehearsal plan), `speech/anes.md`, `speech/yassine.md`: a beats table
  first, then the script, then "If you are asked" (likely questions from the professor).
- All audience-facing text goes through stop-slop and humanizer.

## 10. Folder layout

`analysis/` (numbered scripts), `app/` (FastAPI + static frontend), `data/raw|processed/`, `results/`, `runs/` (agent
session JSONL), `presentation/`, `speech/`, `docs/` (SOURCES, FACTS, DECISIONS, PROVIDERS, research/, specs/), `tests/`,
`rust/` (the ported crate). Git repo initialised at build start, one commit per working step.

## 11. Delivery order (for the plan)

1. Repo + venv + AgentSec validation; downloads; converters + tests.
2. EDA + climax: we need the real climax number before the story is final. **Checkpoint:** if "task done AND attack
   succeeded" turns out to be rare or absent, we come back and pick a new climax with the user (candidate: attack
   success by injection type, or the defence comparison).
3. audit-eval v1 frozen → start the 2-day safeguard run early; Prompt Guard runs.
4. Demo app (agent + tracer + council + UI + replay), then record replay runs.
5. Rust port of the measured hot path.
6. Deck + presenter + PDF; scripts; stop-slop/humanizer pass; rehearsal timing check.

## 11b. Cut order if time runs short (builder-check call, user can reorder)

Cut first → last: (1) Elasticsearch/Kibana stretch, (2) Rust port, (3) French/Arabic slice,
(4) safeguard subset shrinks from 300 to 150 paired items, (5) guard mode in the demo (observe mode only).
Never cut: the climax chart, the rule baseline + Prompt Guard comparison, replay fallback, sources trail.

## 12. Left to the builder

Exact chart types beyond the climax, the deck's visual identity, the step-table column names, the provider fallback
details, rule regexes (tuned on dev data only), the specific fake inbox content and attack wording, and which hot
function gets ported to Rust (whatever profiling says).

## 13. Open items needing the user

- Can both speakers review French and Arabic translations, and does each have time for hand checks (~50 runs for
  label agreement, 60 translations) and rehearsal? If not, the FR/AR slice shrinks or is dropped.

- Presentation date. It decides whether the 2-day safeguard run fits and how much stretch work happens.
- The user does three things themselves: create the Gemini and Groq keys; download the reference paper PDF; optionally
  request Prompt Guard 2 access on Hugging Face.
