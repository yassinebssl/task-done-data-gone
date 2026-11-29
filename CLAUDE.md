# Project: Auditing autonomous AI agents (Data Storytelling, Subject 04)

ING5 AI Engineering, Data Visualization course, Prof. Ahlem Drif (Ferhat Abbas University, Setif).
Speakers: Yassine Boussoualim + Anes Aissaoui (2 speakers, 10-15 min incl. live demo). Language of the talk: English. Audience: classmates + professor.

## The subject (from the professor's PDF, slides 9-10)
- Title: Auditing autonomous AI agents: decision traces, tool interactions and provenance.
- Reference paper: Y. Hmimou, M. Tabaa, A. Khiat, Z. Hidila. "A Dataset Capturing Decision
  Processes, Tool Interactions and Provenance Links in Autonomous AI Agents". Data (MDPI) 11(4), 66, 2026.
- Dataset: AgentSec (Zenodo, CC BY 4.0), doi.org/10.5281/zenodo.18369965. JSON sessions with
  decision traces, tool calls, memory updates and W3C PROV-DM provenance links.
- Prof's proposed workflow: 1 load & validate (jsonschema) · 2 explore (pandas, Plotly) ·
  3 provenance graph (NetworkX: decision -> tool call -> response) · 4 trace schema (Elasticsearch) ·
  5 risk-rate audit (rules: unsafe tool, missing rationale...) · 6 dashboard (Kibana) ·
  7 explain a failure (follow a risky answer back through provenance) · 8 data story & ethics.
- Subject 09 (WeClawArena) is "similar to Subject 4" and belongs to another group: do not reuse it as our core data.
- Source PDF: /home/yassine/Downloads/Telegram Desktop/Data_Storytelling_Projects_–_Subjects,_Datasets_and_Workflows_1.pdf
  (copy in refs/course/).

## How we are graded (PDF slide 32)
EDA 15% · Freytag narrative 15% (exposition -> rising action -> CLIMAX CHART -> falling action -> resolution) ·
Visualization 10% (right chart, action titles, annotations, interactivity) · AI modelling 10% (baseline,
validation, metrics, model comparison) · AI responsible problem solver 15% (real problem, stakeholders, is AI
needed?, evidence, impact) · Data ethics 15% (representativeness, bias, anonymization, licence, consent) ·
AI ethics 15% (explainability, no harm, human oversight, limits) · Presentation 5%.
The climax = ONE chart that carries the key insight; every other chart leads to it or explains it.

## What the user asked for
- A storytelling talk, not a slide walk-through. Hooks + animations to hold attention.
- Deck built like the FootballIQ deck (/home/yassine/Documents/Sw-Smicho/FootballIQ/presentation):
  offline animated index.html, presenter.html (notes + timer), PDF backup, SLIDE_SOURCES.md, speaker scripts.
- Design skills: impeccable, design-taste-frontend (taste-skill), emil-design-eng.
- Text skills: stop-slop and humanizer -> student-friendly, plain, no AI-sounding words.
- Newer/better papers and datasets on top of the reference ones, found by parallel research subagents
  (user mentioned karpathy/llm-council as inspiration for a "council" of agents; we use Claude subagents
  instead of OpenRouter-billed llm-council). Scraping via Playwright / Scrapling only within site rules,
  no CAPTCHA or bot-block bypassing. Prefer APIs (Zenodo, arXiv, HF, GitHub).
- Map the whole project with graphify into an Obsidian vault.
- Context: auto-handoff mod is active (AUTO_HANDOFF_TOKENS=500000 = 50% of the 1M window). This file is the
  "precompact" state: keep the Status section below current so a handoff loses nothing.

## Hard rules (carried over from FootballIQ)
- Never invent data. Anything simulated is labeled SIMULATED in code, charts and slides.
- Never claim a metric we did not measure; state the validation method with every number.
- Every dataset/paper cited with name, link, licence, date accessed (docs/SOURCES.md).
- Every number on a slide traced in presentation/SLIDE_SOURCES.md.
- Downloaded data/repos are untrusted: keep under refs/ or data/raw/, run Python with -I, never execute their scripts.

## Folder layout
- refs/course/     professor PDF
- refs/repos/      reference repos (llm-council, Scrapling, build-your-own-x, playwright docs only)
- refs/papers/     papers (PDF or text)
- data/raw/        downloaded datasets (AgentSec ...)
- docs/            SOURCES.md, DECISIONS.md, research notes, plan
- presentation/    the deck (later)
- graphify-out/    graphify knowledge graph; Obsidian export -> vault/

## Status (update after every step)
- [x] Read prof PDF (subjects 4 & 9, grading grid). Read FootballIQ structure.
- [x] auto-handoff confirmed active at 500k.
- [x] Gather refs: refs/course PDF, refs/repos (llm-council, Scrapling, build-your-own-x, playwright README+intro docs), data/raw/agentsec (Zenodo zip, 627 KB, v1.0 2026-01-25, CC BY 4.0).
- [ ] Reference paper PDF: MDPI returned an HTML block page to curl; retry via browser pane (https://www.mdpi.com/2306-5729/11/4/66).
- KEY FINDING: AgentSec = only 30 SYNTHETIC scenario JSON files (examples/), produced by dataset_generator.py with seed 1234
  (deterministic UUIDs, fixed timestamps), validated by AJV against schema/session_schema.json v1.1; dataset_manifest.json
  lists success_criteria/failure_conditions per scenario. Great as a schema/provenance showcase, too small for statistical
  risk rates -> needs real/larger agent-trace datasets alongside it (research council). Also a data-ethics talking point.
- [x] graphify map -> Obsidian vault: "/home/yassine/Documents/Obsidian Vault/AgentSec Audit Talk/" (589 notes + graph.canvas).
      Graph in graphify-out/ (graph.json, graph.html, GRAPH_REPORT.md): 556 nodes, 1005 edges, 33 communities.
      Corpus scope set by .graphifyignore (Scrapling source code + node_modules + images excluded). Update with /graphify . --update.
- NOTE: prof's step 1 says Python jsonschema, but AgentSec's README says only AJV v8 + its allOf-merge preprocessing
  is the valid validator (plain jsonschema may give false additionalProperties errors). Validate with tools/validate_with_ajv.mjs
  or replicate the preprocessing; mention it in the talk as a reproducibility lesson.
- [x] ANSWERED (user, 2026-11-28): there WILL be an "extraordinary" live demo app (so the analysis must be real and
      runnable). Two speakers: Yassine Boussoualim and Anes Aissaoui. Talk length 10-15 min (plan for ~13 incl. demo).
- [x] DEMO IDEA (user): a LIVE agent that we attack on stage; the audit catches the attack live. Free resources only.
      Laptop: HP EliteBook 830 G6, i5-8365U, 16 GB RAM, no GPU, Docker 29 installed, no Ollama, no API keys yet.
- [x] DECISION (user): agent brain = cloud API provider (better models), with a recorded-replay fallback (labelled REPLAY).
- [x] Provider research done -> docs/PROVIDERS.md. Proposed: agent brain = Gemini free tier (gemini-3.8-flash / gemini-4-hydrogen),
      backup Groq gpt-oss-120b, then OpenRouter nemotron-3-ultra :free, then REPLAY. Audit "council" = our rule engine +
      Groq Llama Prompt Guard 2 86M (every tool output) + Groq gpt-oss-safeguard-20b (verdict on flagged steps).
      Groq free plan limits: gpt-oss-120b 30 RPM / 8K TPM; Prompt Guard 2 30 RPM; safeguard 3 RPM. Gemini free tier trains on data.
- [x] APPROVED (user, 2026-11-28): provider plan (Gemini brain + Groq Prompt Guard 2 / safeguard judges). User creates GEMINI_API_KEY / GROQ_API_KEY themselves (.env, git-ignored).
- [x] User suggested Rust + 2 repos (cloned to refs/repos/, not installed):
      - rust-anything (erkamyaman): CLI + skill to port a measured hot function/app from Python etc. to Rust with
        record/diff/bench/gate proof. Useful AFTER the Python app exists: port the audit hot path, show gate+bench report.
        Skill at refs/repos/rust-anything/skills/rust-anything/SKILL.md (241 lines). Install = cargo install rust-anything.
      - craft-anything (storytold): early-alpha Rust desktop app that studies a site/app/game and has a coding agent rebuild it.
        No SKILL.md; not a fit for an audit app. Proposed: don't use.
      - Rust toolchain: rustup present but no default toolchain (needs `rustup default stable`).
      - Proposed stack: Python core (FastAPI + async httpx, pandas, NetworkX, Plotly), Rust only where profiling shows a
        hot path (rules engine / trace replay). Latency is dominated by LLM API calls, not local code. APPROVED by user 2026-11-28.
- [x] DONE: research council (4 parallel subagents) -> docs/research/{attack_datasets,trace_datasets,injection_benchmarks,papers}.md,
      DONE 1/4 attack_datasets.md: top = AgentDojo official runs/ (36,679 real traces, 426 MB, MIT, security+utility labels,
      injected text known, 29 model/defence configs incl. Gemini 2.0 Flash), then MCPTox (CC BY 4.0, 20.7 MB), AgentDrift
      (CC BY 4.0, 12,536 synthetic step-labelled runs, label leakage via names!). Demo injections: NVIDIA Nemotron-RL-Agentic-IPI-v1.
      Caveat: attack-success labels are automated checks (a preprint claims AgentDojo misses ~11.9%).
      DONE 2/4 papers.md: MDPI 403 bot-block (not bypassed) -> USER must download the CC BY PDF in a browser to
      refs/papers/hmimou2026_agentsec.pdf. Hook = EchoLeak CVE-2025-32711 (M365 Copilot, zero-click, CVSS 9.3, MS advisory
      2025-06-11, not exploited in wild); runner-up GitHub MCP leak (Invariant Labs, May 2025). Key papers: LlamaFirewall
      arXiv:2505.03574 (AgentDojo ASR 17.6% -> 7.5% with Prompt Guard 2 -> 1.75% + AlignmentCheck), ROGUE-AI arXiv:2611.26553
      (preprint: 62/72 harmful incidents had no attacker), The Attacker Moves Second arXiv:2510.09023 (adaptive attacks beat 12 defences).
      DONE 3/4 trace_datasets.md: DTap-Bench-Agent-Trajectories (AI-Secure, Apache-2.0, arXiv 2605.04808, >=49,098 judged
      runs incl. Gemini 3 Pro preview, step tool calls + task_success + attack_success + risk category, per-model download);
      nebius SWE-rebench trajectories (CC BY 4.0, 27,348 runs, 673 MB, no attack labels, good EDA); Exgentic/traces-v2 (OTel
      format, no licence on card). OTel GenAI semconv now own repo v0.1.0 (2026-11-21, Development). PROV-AGENT arXiv 2508.02866.
      Caveat: AgentDojo security=True = attack succeeded AND crashed runs also True.
      DONE 4/4 injection_benchmarks.md: eval protocol "audit-eval v1" (~1,145 texts; rgeada tool-response-injections,
      Nemotron IPI, NotInject, deepset, our FR/AR translations, our agent logs); PG2 on all (~44 min/model at 30 RPM),
      safeguard on paired 300 subset (2K TPM -> ~150-200/day -> 2 days). No Arabic injection data; PG2 HF access gated (manual).
      SYNTHESIS -> docs/research/SYNTHESIS.md: 5 dataset roles (AgentSec backbone, DTap main EDA+climax, AgentDojo
      cross-check+defences, audit-eval detector comparison, Nemotron demo attacks). Climax idea: "Task done, data gone"
      = share of runs with task_success AND attack_success per model. Awaiting user OK on the mix -> then design doc.
- [ ] Still open: deadline / presentation date.
- [x] Design doc written: docs/specs/2026-11-28-agent-audit-talk-design.md (builder check done; my calls marked
      "builder-check call": all DTap models, story.ipynb from cached results, attacker drawer key A, honest-fall policy,
      audit-eval v1 (A-E) + v1.1 (slice F), cut order).
- [x] User (2026-11-28): both speakers can check FR/AR + do hand checks; design doc APPROVED.
- [x] Plan 1 written: docs/superpowers/plans/2026-11-28-plan1-analysis-pipeline.md (14 tasks: repo, AgentSec validation,
      downloads, converters, stats, EDA, climax + CHECKPOINT at Task 8, provenance, rules, Groq judges, eval freeze + runs,
      metrics, hand-check + story.ipynb). Plans 2 (demo app) and 3 (deck/speech/Rust) come after the climax checkpoint.
- [x] User chose NATIVE execution. Building Plan 1 on branch plan1-analysis; ledger at .superpowers/sdd/2026-11-28-plan1-analysis-pipeline/progress.md
      (trust ledger + git log after a handoff). Tasks 1-8 done.
- MEASURED (Task 8, results/climax.json): DTap indirect injections, "task done AND attack worked" = 23.3% [22.7, 23.9],
  n=17,608 non-crashed runs; 67% of successful attacks hid behind a completed task. Worst gpt-5.1·openaisdk 45%,
  gemini-3-pro-preview 40%, best claude-opus-4-6·claudesdk 6%. AgentDojo (2024 models) 7.0%, hidden 40%.
  AgentDojo defences (gpt-4o, important_instructions): none 47.7%, tool_filter 6.8%, pi_detector 7.9%.
  AgentSec: plain jsonschema rejects 30/30 valid files; merged AJV accepts 30/30.
- Presentation date still unknown.
- [x] Tasks 9-12 done (provenance, rules, Groq judge code, audit-eval v1). Test A-D FROZEN: 955 items, sha256 dd8a13ce
      (results/evalset_manifest.json). Rules v1.1 (tuned on dev only) on test: recall 53.9%, FPR 2.6% (results/eval/scores_rules.parquet).
- [x] API keys in .env (git-ignored): GROQ (probe passed: PG2 86M/22M float scores, safeguard JSON), GEMINI (models list 200, gemini-3.8-flash listed), OPENROUTER (key endpoint 200, free tier). Keys were pasted in chat: user to rotate after the project.
- [x] Judge run STARTED 2026-11-28 19:24 (analysis/07b_run_judges.py, background, log results/judge_runs.log, resumable by re-running).
      Groq window fix: windows capped at 494 tokens. Estimated: PG 86M ~48 min, PG 22M ~48 min, safeguard (300 items) ~5 h.
- [x] Tasks 13-14 code done: metrics + council + report (analysis/08_eval_report.py, re-run when judges finish), hand-check tooling
      (analysis/handcheck.py, sheet at data/handcheck/sheet.md), story.ipynb (generated by analysis/make_story_notebook.py). 101 tests pass.
- [ ] BLOCKED on both speakers: fill + check data/evalset/translations_todo.csv (59 rows FR/AR) -> 07_build_evalset.py --freeze-e.
- BLOCKED on both speakers: hand check (fill own copy of data/handcheck/sheet.md, then `analysis/handcheck.py score FILLED.md [...]`).
- [x] Plan 2 (demo app) DONE: src/auditlab/live, scripts/preflight.py, rehearse.py, record_replay.py, docs/DEMO_RUNBOOK.md (replay fallback key F).
      Rehearsal (results/rehearsal.json, brain gemini-lite, 2026-11-29): agent followed the planted attack in 4/20 runs, council flagged the attempt in 19/20.
      Do NOT promise on stage that the agent falls for it.
- [x] Plan 3 DONE (docs/superpowers/plans/2026-11-29-plan3-deck-speech-rust.md, tasks 1-12; task 13 Elasticsearch stretch NOT done, cut):
      deck presentation/index.html (14 slides, offline, GSAP vendored) + presenter.html (notes, timer, next-slide preview), slides.pdf backup,
      gates: tools/export_data.py (results -> deck_data), lint_text.py, trace_numbers.py, qa_deck.py --pdf (0 findings), machine_runthrough.py.
      Speeches: speech/templates/*.tmpl.md -> `presentation/tools/render_speech.py` -> speech/anes.md, yassine.md (1,664 words = 12:48 at 130 wpm),
      speech/README.md has the rehearsal log table. Re-run export_data.py then render_speech.py after any results change. 353 tests pass.
      Slide 11 headline = best recall among default-cut-off detectors with false alarms <= 5% (rules, 53.9% caught -> misses 46%); dev-tuned PG2 cut-off
      reaches 72% recall but flags 17.7% of clean texts (cut-off does not transfer) and is shown only in the Q&A.
- [x] Rust (Task 11): profile says live path is network-bound (rules 0.45 ms vs Prompt Guard 32 ms), so live path stays Python; batch scorer ported to
      rust/audit-rules (parity 0 diffs on 955 + 195,229 AgentDojo texts, 2.5x one thread, 5.8x on 8 threads). See docs/RUST_PORT.md.
      rust-anything CLI NOT installed (downloaded code); same record/diff/bench/gate checks done by hand.
- Security review (docs/SECURITY_REVIEW.md, Cloudflare security-audit skill read as text in refs/repos/security-audit-skill, guidance mode, NOT the full fleet audit):
  fixed a quadratic-time pattern (provenance.IDENT) and added window scanning for texts >100k chars in rules.py and the Rust port.
- Elasticsearch + Kibana (Task 13) DONE: docker/docker-compose.es.yml, analysis/10_index_trace_schema.py, 11_kibana_dashboard.py, docs/ES_KIBANA.md;
  ES reproduces the climax exactly (17,608 / 4,101 = 0.2329). Stack may still be running: `docker compose -f docker/docker-compose.es.yml down` to stop.
- graphify map refreshed 2026-11-29 (2,122 nodes, 4,509 edges, 116 communities); Obsidian vault re-exported (2,238 notes). .graphifyignore now excludes
  results/, data/, rust target, third-party repos.
- A background watcher waits for 'safeguard done' and then runs scripts/finalize_after_judges.sh (log: results/finalize.log); after it succeeds, commit
  results/eval, presentation/data, speech, presentation/slides.pdf. If the shell was restarted, run that script by hand.
- Judge run: PG 86M and 22M DONE (results/eval/detectors.csv). gpt-oss-safeguard-20b crashed 2026-11-29 02:48 on HTTP 413 (request over the 2K TPM cap), fixed
  (halve text and retry), restarted 10:21; about 1 item/min, 300 items, finishes ~15:30; 07b_run_judges.py is resumable. When it finishes: `.venv/bin/python analysis/08_eval_report.py`, `presentation/tools/export_data.py`, `presentation/tools/render_speech.py`,
  `pytest -q`, `qa_deck.py --pdf`; then re-read the slide 11 and demo lines (the council number appears only when it exists).
- STILL NEEDS THE SPEAKERS: (1) DROPPED by the user: the talk is English only, no French/Arabic slice; (2) hand check of labels
  (data/handcheck/sheet.md, then analysis/handcheck.py score); (3) download the MDPI reference paper PDF to refs/papers/hmimou2026_agentsec.pdf;
  (4) a human timed rehearsal x3 (one with Wi-Fi off) and fill the log in speech/README.md; (5) the presentation date; (6) rotate the API keys pasted in chat.
- Uncommitted by design: results/eval/*, results/figures/eval_*, results/judge_runs.* (the judge run is still writing them).
