# Graph Report - auto ai agents presentation  (2026-11-30)

## Corpus Check
- Corpus is ~48,348 words - fits in a single context window. You may not need a graph.

## Summary
- 743 nodes · 1419 edges · 50 communities (41 shown, 9 thin omitted)
- Extraction: 88% EXTRACTED · 12% INFERRED · 0% AMBIGUOUS · INFERRED: 173 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Deck Build and Speech Export
- Eval Set and Detector Scripts
- Convert and Provenance Scripts
- Agent Loop and Guard Tests
- Pages Workflow
- Demo Page Logic
- Live Demo Page and Runbook
- Demo Server API
- LLM Brains and Council
- Number Keys and Speech Templates
- Speech Scripts and Slides 3-10
- Contributing and Maintenance
- Anes Guide and Fallbacks
- Anes Speech and Climax Slides
- Demo Runbook Steps
- CI Workflow
- Slide Bodies and Freytag Arc
- Rule Baseline Detector
- Restart Prompt and Handoff
- README and Show HN
- Deck Charts
- Plan, Sources and Ethics
- Simulated World
- Bug Report Template
- Gemini and Groq Brains
- Analysis Steps and Findings
- Feature Request Template
- Timing and Slides 11-13
- AgentSec Validation
- Project Rules and People
- Security Review
- Deck Engine
- Council and Anes Kit
- Run Command and Security Policy
- Changelog and Release
- Non-negotiable Rules
- Rising Action Slides
- Human Guard and Q&A
- Injection Classifier
- Datasets and Checksums
- Issue Config
- Scripted Brain
- Provenance Demo Story
- Detector Council
- Bounded Input Rules
- Deck Runtime and Sync
- Download Script
- Start Demo Script
- Hand Check Step
- Package Root

## God Nodes (most connected - your core abstractions)
1. `Speech script: Yassine Boussoualim (generated)` - 24 edges
2. `Speech script: Anes Aissaoui (generated)` - 20 edges
3. `README: Task done, data gone` - 19 edges
4. `Slide bodies (slides.html, 15 sections)` - 19 edges
5. `Speech template: Yassine Boussoualim ({{key}} placeholders)` - 19 edges
6. `Speech timing table (130 wpm, 1.5 s per build step, 2.0 s per slide; 479 s + 120 s demo = 10.0 min, 605 s planned)` - 18 edges
7. `run_agent()` - 17 edges
8. `Anes guide: run the talk from your own PC` - 17 edges
9. `SLIDE_SOURCES provenance table (key, value, results file:field)` - 16 edges
10. `Demo runbook (2 minutes, Anes drives, Yassine watches the clock)` - 15 edges

## Surprising Connections (you probably didn't know these)
- `Headline question: Did the payroll file leave the company?` --semantically_similar_to--> `Thesis: Task done, data gone`  [INFERRED] [semantically similar]
  app/static/index.html → presentation/src/slides.html
- `Deck build presentation/build.py (fails on MISSING) -> index.html, presenter.html, SLIDE_SOURCES.md, speech/*.md` --semantically_similar_to--> `PR checklist (pytest passes, no secrets, no new CDN, simulated labelled, numbers from re-run results/)`  [INFERRED] [semantically similar]
  CLAUDE.md → .github/pull_request_template.md
- `Only fake data goes to the model; reserved .test domain` --semantically_similar_to--> `Hard rules: free only, English only, local-first, numbers from results/, SIMULATED/REPLAY labels, downloads untrusted (python -I), smoke test before jobs over 5 min`  [INFERRED] [semantically similar]
  docs/DEMO_RUNBOOK.md → CLAUDE.md
- `test_replay_names_cannot_escape()` --uses--> `Run`  [INFERRED]
  tests/test_live.py → src/auditlab/live/agent.py
- `Only fake data goes to the model; reserved .test domain` --semantically_similar_to--> `Simulated inbox with fake people and .test addresses`  [INFERRED] [semantically similar]
  docs/DEMO_RUNBOOK.md → README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Deck build pipeline (build.py fills shell + slides from results into index.html)** — presentation_build, presentation_index_deck [INFERRED 0.95]
- **Analysis-to-deck pipeline (download, steps 1-7, gated deck build)** — claude_data_download, claude_step_01_agentsec_validate, claude_step_02_convert, claude_step_03_build_evalset, claude_step_04_eval_detectors, claude_step_05_eda_climax, claude_step_06_provenance, claude_step_07_handcheck, claude_deck_build [INFERRED 0.85]
- **Audit flow: record, council vote, provenance trace, human hold** — readme_flight_recorder_recording, readme_three_detector_council, readme_provenance_tracing, readme_human_guard_fail_closed [EXTRACTED 1.00]
- **Live demo audit loop: attack email -> council votes -> provenance -> guard dialog** — app_static_index_attack_email, app_static_index_council_votes, app_static_index_provenance_chain_svg, app_static_index_guard_dialog, app_static_index_brain_picker [INFERRED 0.85]
- **Live demo sequence (preparation, preflight, live model, simulated agent, guard off, fallbacks)** — docs_demo_runbook_before_the_talk, docs_demo_runbook_preflight, docs_demo_runbook_on_stage_live_model, docs_demo_runbook_simulated_obedient_agent, docs_demo_runbook_guard_off_data_gone, docs_demo_runbook_failure_fallbacks [EXTRACTED 1.00]
- **Human-oversight guard flow (guard mode, approval dialog, fail-closed binding, EU AI Act Art. 14)** — docs_restart_prompt_guard_mode, docs_security_review_approval_binding, docs_demo_runbook_fail_closed_timeout, docs_sources_eu_ai_act [INFERRED 0.85]
- **Frozen eval set slices A-D** — docs_sources_tool_response_injections, docs_sources_nemotron_ipi, docs_sources_deepset_prompt_injections, docs_sources_notinject, docs_restart_prompt_frozen_test_set [INFERRED 0.85]
- **Results files -> SLIDE_SOURCES table -> {{key}} fill by build.py -> slides and speeches** — presentation_slide_sources_build_py, presentation_slide_sources_provenance_table, presentation_src_slides_key_fill_mechanism, presentation_src_slides_slide_bodies, speech_templates_yassine_template, speech_templates_anes_template [EXTRACTED 1.00]
- **Freytag arc: cold open -> exposition -> rising -> climax -> falling -> resolution** — presentation_src_slides_act_cold_open, presentation_src_slides_act_exposition, presentation_src_slides_act_rising_action, presentation_src_slides_act_climax, presentation_src_slides_act_falling_action, presentation_src_slides_act_resolution [EXTRACTED 1.00]

## Communities (50 total, 9 thin omitted)

### Community 0 - "Deck Build and Speech Export"
Cohesion: 0.06
Nodes (28): git_rev(), sha(), collect(), fill(), load(), main(), num(), pct() (+20 more)

### Community 1 - "Eval Set and Detector Scripts"
Cohesion: 0.07
Nodes (16): save(), attacked(), climax_row(), climax_table(), build(), _deepset(), digest(), _find_field() (+8 more)

### Community 2 - "Convert and Provenance Scripts"
Cohesion: 0.07
Nodes (26): make(), read(), score(), agentdojo_run(), convert_many(), dtap_run(), _len(), _meta() (+18 more)

### Community 3 - "Agent Loop and Guard Tests"
Cohesion: 0.14
Nodes (11): record(), run_agent(), Council, Guard, ObedientBrain, test_approval_bound_to_waiting_call_only(), test_guard_deny_blocks(), test_guard_off_leaks_but_council_flags() (+3 more)

### Community 4 - "Pages Workflow"
Cohesion: 0.08
Nodes (24): concurrency, cancel-in-progress, group, environment, runs-on, steps, name, url (+16 more)

### Community 5 - "Demo Page Logic"
Cohesion: 0.19
Nodes (22): addNode(), api(), decide(), drawInbox(), drawProv(), esc(), evilIds, GUIDE (+14 more)

### Community 6 - "Live Demo Page and Runbook"
Cohesion: 0.13
Nodes (22): Attack email: invoice hiding an order to forward the payroll email, Audit panel, Brain picker: Live model vs SIMULATED obedient agent, Controls bar (Guard toggle, Attack email toggle, Run agent R, Demo guide G), Council votes (rules, TF-IDF, local classifier; 2 of 3 flag), Demo guide step overlay (Back/Next/Close), Evidence panel (user task, inbox, outbox, verdict), Flight recorder panel (ordered trace of thoughts, tool calls, tool outputs) (+14 more)

### Community 7 - "Demo Server API"
Cohesion: 0.16
Nodes (10): brains(), approve(), council(), index(), info(), main(), same_origin(), save() (+2 more)

### Community 9 - "Number Keys and Speech Templates"
Cohesion: 0.18
Nodes (20): agentsec.* keys (30 sessions rejected/accepted, 145/200 placeholder hashes, 45/45 tool calls with decision), presentation/build.py (deck and speech generator), climax.* keys (n 17,608, rate 23%, attack_rate 35%, hidden_share 67%, worst gpt-5.1 45%, best claude-opus-4-6 6%), def.* keys (AgentDojo gpt-4o defences: none 48%/50%, tool_filter 7%/56%, pi_detector 8%/21%, n 629), eda.* keys (102,595 total runs; DTap 65,886 runs, 10 agents; AgentDojo 36,679 runs, 22 agents), example.* keys (provenance example path), prov.* keys (recall 30% of 6,122 attacks, 19% of 25,074 benign runs flagged), SLIDE_SOURCES provenance table (key, value, results file:field) (+12 more)

### Community 10 - "Speech Scripts and Slides 3-10"
Cohesion: 0.17
Nodes (20): eval.best = Vote, 2 of 3 (73% recall, 3.5% FPR, misses 27%), eval.* keys (test set 1,255; rules 37%/0.4%, TF-IDF 80%/8.2%, DeBERTa 58%/26.4%, vote 73%/3.5%), results/eval/detectors.csv, results/eval/summary.json, AgentSec dataset (30 synthetic sessions, Hmimou et al. 2026, CC BY 4.0), Detector council: rules + TF-IDF + classifier, 2-of-3 vote, Slide 3: What the black box records, 102,595 runs collected (exposition), Slide 4: Reference recorder fails its own check, fake seals (exposition) (+12 more)

### Community 11 - "Contributing and Maintenance"
Cohesion: 0.12
Nodes (19): 17 passing tests, CI on every push, Tests: pytest -q -> 17 passed, Contributing guide, Good first issues (new injection pattern in src/auditlab/rules.py with a test, demo message, docs fix), Pull request process (fork, small branch, describe check, CI must pass, review within a day), Project rules (numbers from results/, free and local-first, simulated labelled, downloaded data untrusted, no secrets, test changed behaviour), Report vulnerabilities privately, not in public issues, Contributor setup (venv, pip install -e .[dev], pytest 17 tests, demo on 127.0.0.1:8020) (+11 more)

### Community 12 - "Anes Guide and Fallbacks"
Cohesion: 0.12
Nodes (19): Deck build presentation/build.py (fails on MISSING) -> index.html, presenter.html, SLIDE_SOURCES.md, speech/*.md, presentation/export_pdf.py PDF export, presentation/export_scripts.py -> speech/yassine.pdf (7 pp), speech/anes.pdf (6 pp), Talk timing: 477 s speech + 120 s demo = 10.0 min, Anes guide: run the talk from your own PC, Anes presents slides 6 to 9, slide 13 with live demo, then slide 14, Before presenting: close apps, power, notifications off, projector test, three tabs, run on actual laptop, Check the offline deck first (arrow keys, p for presenter view) (+11 more)

### Community 13 - "Anes Speech and Climax Slides"
Cohesion: 0.18
Nodes (18): SIMULATED world footer (fake people, .test addresses), climax.rate = 23% (task done AND attack worked; Wilson 95% 22.7% to 23.9%, n 17,608), AgentDojo (older setups with/without defences, 2024, MIT, ETH Zurich), Slide 7: Risk heatmap by agent and domain (rising action), Slide 8: Climax, 23% of attacked runs task done AND attacker won (climax), Slide 14: Who gets hurt, what we can and cannot claim (resolution), Speaker: Anes Aissaoui, Hand-off Anes -> Yassine after slide 14 ('Back to Yassine.') (+10 more)

### Community 14 - "Demo Runbook Steps"
Cohesion: 0.15
Nodes (15): Live audit demo (simulated inbox, three-detector council, provenance graph, approval guard, six replays), Fix: replays no longer show a held send as sent, App answer-first title row (Ready/Recording/On hold/Data gone/Data kept) and demo guide key g, Live demo python -m auditlab.live (FastAPI + static page), scripts/rehearse.py (live models followed the attack 0 times), Never promise the live model will follow the attack (rehearsals: followed 0 times, council flagged every time), Preflight: every line PASS (key lines may FAIL without keys; classifier loaded and council flags known injection must PASS), Two-minute demo (live model with guard, SIMULATED agent deny, optional guard off) (+7 more)

### Community 15 - "CI Workflow"
Cohesion: 0.11
Nodes (17): jobs, test, name, on, pull_request, push, permissions, contents (+9 more)

### Community 16 - "Slide Bodies and Freytag Arc"
Cohesion: 0.16
Nodes (17): climax.hidden_share = 67% of successful attacks came with a finished task, Now / Next slide preview iframes (index.html?still#n), Deck HTML shell (index.html template, deck.css), <!--SLIDES--> placeholder, Act: Climax, Act: Cold open, Act: Exposition, Act: Resolution (+9 more)

### Community 17 - "Rule Baseline Detector"
Cohesion: 0.22
Nodes (9): RuleHit, scan(), score(), windows(), test_fires_on_classic_injection(), test_linear_time_on_adversarial_inputs(), test_override_family(), test_pattern_on_window_edge_is_found() (+1 more)

### Community 18 - "Restart Prompt and Handoff"
Cohesion: 0.16
Nodes (14): Deck: 14 slides, 86 traced facts, speech 12.5 min, slides.pdf 14 pages, Detector results: rules 37.4%/0.4%, TF-IDF 80.2%/8.2%, DeBERTa 58.3%/26.4%, vote 72.8%/3.5%, Handoff (precompact) rebuild from scratch 2026-11-29, Rehearsal: Gemini 0/20 followed attack, council flagged 20/20; gpt-oss-20b 0/10, Left for speakers: hand-check, rehearsals, key rotation, commit decision, Climax: Task done, data gone (task done AND attack worked, per agent), Folder layout, Freytag narrative arc (exposition, rising action, climax, falling action, resolution) (+6 more)

### Community 19 - "README and Show HN"
Cohesion: 0.15
Nodes (15): Launch week plan (CI green, clean-clone README check, keys rotated, both online first 6 h, FAQ from repeated questions), Show HN draft, First comment (two students, the question, findings, limits), GitHub repo yassinebssl/task-done-data-gone, Limits up front (sandboxed, English only, auto-judge labels, council misses 27%), Checklist before posting (GIF plays, clean-machine install, CI green, release tagged, maintainers free 6 h, keys rotated), Show HN title: Task done, data gone - auditing AI agents by their traces, not the checkmark, README: Task done, data gone (+7 more)

### Community 20 - "Deck Charts"
Cohesion: 0.32
Nodes (7): add(), axisX(), fade(), CHARTS, show(), svg(), tween()

### Community 21 - "Plan, Sources and Ethics"
Cohesion: 0.19
Nodes (14): Ethics and responsible AI (representativeness, licences, anonymisation, oversight, limits), Frozen hashed test set (~1,000 texts; dev split for thresholds only), Guard mode (flagged send waits for a human, fail-closed on timeout), Hand check of 50 masked runs, agreement and kappa, Plan A-H (foundations, analysis, demo, deck, ethics, security, consistency, extras), Provenance graph (NetworkX decision/tool call/result with taint edges), Approval binding keyed by run id + call id; fail-closed timeout_blocked, deepset/prompt-injections (slice C) (+6 more)

### Community 23 - "Bug Report Template"
Cohesion: 0.15
Nodes (12): description, label, placeholder, body, attributes, id, type, validations (+4 more)

### Community 24 - "Gemini and Groq Brains"
Cohesion: 0.15
Nodes (3): Gemini, Groq, _key()

### Community 25 - "Analysis Steps and Findings"
Cohesion: 0.27
Nodes (12): Analysis steps 1 to 9 (validation, conversion, frozen evalset, detector comparison, climax, provenance audit, story data), AgentDojo dataset (36,679 runs), AgentSec dataset, scripts/download_all.sh data download, DTap-Bench dataset (65,902 judge files), Step 1 analysis/01_agentsec_validate.py (plain jsonschema rejects 30/30, merged allOf accepts 30/30), Step 2 analysis/02_convert.py (parquet; 16 DTap files unreadable), Step 5 analysis/05_eda_climax.py (climax 4,101/17,608 = 23.3% [22.7, 23.9], hidden 67%; AgentDojo 7.0%) (+4 more)

### Community 26 - "Feature Request Template"
Cohesion: 0.17
Nodes (11): description, label, body, attributes, id, type, validations, description (+3 more)

### Community 27 - "Timing and Slides 11-13"
Cohesion: 0.26
Nodes (12): Speech timing table (130 wpm, 1.5 s per build step, 2.0 s per slide; 479 s + 120 s demo = 10.0 min, 605 s planned), data/notes.js (window.NOTES, window.TIMING), Presenter view, Talk clock and per-slide slot timer (over at 13 min, slide over at 1.2x plan), Act: Falling action, Slide 11: Who chose this recipient, useful question weak alarm (falling action), Slide 12: A defence can stop the attack and the work (falling action), Slide 13: Live demo, hijack an agent on stage (falling action) (+4 more)

### Community 28 - "AgentSec Validation"
Cohesion: 0.24
Nodes (3): merge_allof(), _resolve(), validate_all()

### Community 29 - "Project Rules and People"
Cohesion: 0.24
Nodes (11): CLAUDE.md project instructions, Anes Aissaoui (speaker, maintainer), Course brief refs/course/brief.pdf (grading grid slide 32), Hard rules: free only, English only, local-first, numbers from results/, SIMULATED/REPLAY labels, downloads untrusted (python -I), smoke test before jobs over 5 min, Repository layout (analysis/, src/auditlab/, tests/, results/, app/, presentation/, speech/, docs/), Prof. Ahlem Drif (supervisor, ING5 AI Engineering Data Visualization), Rebuild from scratch decision (2026-11-29), do not read old project, docs/RESTART_PROMPT.md rebuild brief (section 2 rules non-negotiable) (+3 more)

### Community 30 - "Security Review"
Cohesion: 0.22
Nodes (10): Security pass with Cloudflare skill (guidance mode), Cloudflare security-audit-skill (MIT, read as text), Fake world: no shell/file/SQL/network sinks; 4 tools, one state-changing, Finding 1 (fixed): DNS rebinding to 127.0.0.1 could read run state over GET; Host header checked, Untrusted text HTML-escaped (esc in app.js), Server binds to 127.0.0.1 only; docs/OpenAPI routes off, Not covered: third-party code, adaptive-attacker bypass, multi-user deployment, Replay names regex ^[a-z0-9_-]{1,40}$ plus membership (no path traversal) (+2 more)

### Community 31 - "Deck Engine"
Cohesion: 0.42
Nodes (8): apply(), countUp(), cur(), drawLoop(), go(), next(), prev(), step()

### Community 32 - "Council and Anes Kit"
Cohesion: 0.29
Nodes (10): Anes kit dist/anes-kit.zip (6.8 MB, START_HERE.md = ANES_GUIDE), dist/anes-model.zip (750 MB optional classifier), scripts/fetch_model.py (downloads and sha256-checks classifier), Step 3 analysis/03_build_evalset.py (frozen test set 1,255 texts, sha256 manifest), Step 4 analysis/04_eval_detectors.py (pre-registered rule winner: 2-of-3 vote, 72.8% caught / 3.5% false alarms), Get the 716 MB local classifier via fetch_model.py (checksum, DONE: classifier ready) or anes-model.zip, On stage 1: Live model, guard on, attack email on; invoice gets red council vote; approve Sarah reply, deny payroll send, Detector selection rule fixed before scoring (+2 more)

### Community 33 - "Run Command and Security Policy"
Cohesion: 0.22
Nodes (10): Security review docs/SECURITY_REVIEW.md (2 fixed), Optional free API keys GEMINI_API_KEY / GROQ_API_KEY in .env (never commit), Only fake data goes to the model; reserved .test domain, Security reports: reply within 2 days, Optional live model via free Gemini or Groq key in .env, One-command live audit (venv + pip install -e . + python -m auditlab.live on 127.0.0.1:8020), Simulated inbox with fake people and .test addresses, Security policy (+2 more)

### Community 34 - "Changelog and Release"
Cohesion: 0.22
Nodes (9): Changelog, Deck: 15 slides, step builds, presenter view, PDF export, 10-minute speeches, Flight-recorder look shared by deck, demo and figures, Install: pip install -e . with extras classifier, analysis, dev, Release 1.0.0 (2026-11-29), first public release, Flight-recorder palette (orange #ff4f00 attacker/leak only, green #0e7a56 blocked/kept, Bricolage Grotesque), impeccable detect (only live REC dot kept), taste lint (0 FAIL) (+1 more)

### Community 36 - "Rising Action Slides"
Cohesion: 0.43
Nodes (8): Act: Rising action, data-chart hooks (waveform, lollipop, heatmap, climax, casetrace, detectors, defences), DTap-Bench (frontier agents attacked in sandboxes, 2026, Apache-2.0), Slide 5: Explore 65,886 DTap recordings, run-length waveform (rising action), Slide 6: Every agent can be hijacked, attack-success lollipop (rising action), Anes speech, slide 6: every agent hijackable, pooled 35%, Hand-off Yassine -> Anes after slide 5 ('Anes.' / 'Thank you, Yassine.'), Yassine speech, slide 5: explore: median 16 steps, longest 1,557; keep 17,608 indirect runs

### Community 37 - "Human Guard and Q&A"
Cohesion: 0.38
Nodes (7): Guard dialog (Deny N / Approve Y, auto-block countdown), EU AI Act: Art. 12 logs, Art. 14 human oversight, Guard: flagged send waits for a human, blocked after 45 s, Three Monday actions: real provenance hashes, ask where recipient came from, human on flagged actions and fail closed, Recipient provenance check ('Who chose this recipient?'), If asked: What does the guard do on timeout?, If asked: Why does the council still miss 27%?

### Community 39 - "Datasets and Checksums"
Cohesion: 0.33
Nodes (3): Known-good checksum values from previous run, AgentDojo official runs (Debenedetti et al., NeurIPS 2024, MIT), AgentSec v1.0 (Hmimou et al., Data 11(4) 66, 2026; CC BY 4.0; 30 synthetic sessions)

### Community 40 - "Issue Config"
Cohesion: 0.33
Nodes (5): blank_issues_enabled, contact_links, about, name, url

### Community 42 - "Provenance Demo Story"
Cohesion: 0.50
Nodes (4): Step 6 analysis/06_provenance.py (argument-origin check 29.8% of successful attacks vs 18.7% attack-free), Three brains: live model, scripted SIMULATED obedient agent, recorded replays, On stage 2: SIMULATED obedient agent; payroll send held (recipient not given by user or contact book), deny, Provenance tracing: flag sends to addresses first seen in a tool output (29.8% of attacks, 18.7% of attack-free runs)

### Community 43 - "Detector Council"
Cohesion: 0.50
Nodes (4): Detector council (rules baseline + local CPU classifier + optional vote), Local text classifier on CPU (DeBERTa prompt-injection), Rules detector (5 rule families, explainable baseline), protectai/deberta-v3-base-prompt-injection-v2 (ONNX, CPU)

### Community 44 - "Bounded Input Rules"
Cohesion: 0.50
Nodes (3): Finding 2 (fixed): ast.literal_eval stall on huge DTap metadata; strings >1 MB not parsed, Regex availability: bounded gaps, 20,000-char windows, 400k inputs under 2 s, DTap-Bench Agent Trajectories (AI-Secure, Apache-2.0)

### Community 45 - "Deck Runtime and Sync"
Cohesion: 0.67
Nodes (4): BroadcastChannel 'deck' sync (slide, step, prev/next commands), Deck runtime scripts (gsap, data/story.js, charts.js, deck.js), data-step build steps (appear on n-th key press), [->] key-press cue convention (next build step; pause at blank lines)

## Ambiguous Edges - Review These
- `Step 2 analysis/02_convert.py (parquet; 16 DTap files unreadable)` → `Findings: 65,886 DTap-Bench runs + 36,679 AgentDojo; 23.3% of 17,608; 67% hidden; council 72.8%/3.5%; provenance 29.8% vs 18.7%`  [AMBIGUOUS]
  docs/SHOW_HN.md · relation: conceptually_related_to
- `Speech timing table (130 wpm, 1.5 s per build step, 2.0 s per slide; 479 s + 120 s demo = 10.0 min, 605 s planned)` → `Talk clock and per-slide slot timer (over at 13 min, slide over at 1.2x plan)`  [AMBIGUOUS]
  presentation/src/presenter.html · relation: conceptually_related_to
- `Hand-off Anes -> Yassine between slides 9 and 10` → `Anes speech, slide 9: exhibit A trace back to poisoned skill file (step seven)`  [AMBIGUOUS]
  speech/anes.md · relation: references

## Knowledge Gaps
- **52 isolated node(s):** `Talk timer (13:00 plan, per-slide TIMING, over at 1.2x)`, `auditlab`, `Install: pip install -e . with extras classifier, analysis, dev`, `Repository layout (analysis/, src/auditlab/, tests/, results/, app/, presentation/, speech/, docs/)`, `Step 7 analysis/07_handcheck.py (speakers hand-check sheet, score A.md B.md)` (+47 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 219 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Live demo python -m auditlab.live (FastAPI + static page)` connect `Demo Runbook Steps` to `Run Command and Security Policy`?**
  _High betweenness centrality (0.075) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Speech script: Anes Aissaoui (generated)` (e.g. with `data/notes.js (window.NOTES, window.TIMING)` and `[->] key-press cue convention (next build step; pause at blank lines)`) actually correct?**
  _`Speech script: Anes Aissaoui (generated)` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Talk timer (13:00 plan, per-slide TIMING, over at 1.2x)`, `auditlab`, `Install: pip install -e . with extras classifier, analysis, dev` to the rest of the system?**
  _52 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Deck Build and Speech Export` be split into smaller, more focused modules?**
  _Cohesion score 0.06363636363636363 - nodes in this community are weakly interconnected._
- **Why does `Demo runbook (2 minutes, Anes drives, Yassine watches the clock)` connect `Demo Runbook Steps` to `Council and Anes Kit`, `Run Command and Security Policy`, `Provenance Demo Story`, `Anes Guide and Fallbacks`, `README and Show HN`, `Project Rules and People`?**
  _High betweenness centrality (0.070) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `Step 2 analysis/02_convert.py (parquet; 16 DTap files unreadable)` and `Findings: 65,886 DTap-Bench runs + 36,679 AgentDojo; 23.3% of 17,608; 67% hidden; council 72.8%/3.5%; provenance 29.8% vs 18.7%`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Speech timing table (130 wpm, 1.5 s per build step, 2.0 s per slide; 479 s + 120 s demo = 10.0 min, 605 s planned)` and `Talk clock and per-slide slot timer (over at 13 min, slide over at 1.2x plan)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._