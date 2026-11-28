# Labelled agent-attack datasets with tool-call traces

Researcher angle: datasets and benchmarks where a tool-using LLM agent is attacked (indirect prompt injection, tool poisoning, exfiltration, harmful tasks), ideally with released traces and labels.
Checked live on 2026-11-28 against the GitHub API, the Hugging Face Hub API, the arXiv API and the repos' own README/LICENSE files. "unverified" means I could not confirm it from a primary source. WeClawArena is taken by another group and is not considered here.

Size note: "repo size" is the GitHub API `size` field (KB, whole repo including code). HF sizes are summed file sizes from `/api/datasets/<id>?blobs=true`.

## 1. Comparison table

| Dataset | Paper / venue | Licence (exact) | Size & format | Released traces? | Labels | Last update | Laptop / free API | Fit (a) EDA + model comparison | Fit (b) live demo |
|---|---|---|---|---|---|---|---|---|---|
| **AgentDojo official runs** (`runs/` in the repo) | AgentDojo, NeurIPS 2024 D&B, arXiv 2406.13352 | MIT | 36,679 JSON traces, 426 MB, 29 model/defence pipelines | Yes, full message traces | `utility` (bool), `security` (bool = attack succeeded), `attack_type`, exact `injections` text | runs/ last commit 2025-07-25; repo pushed 2026-06-02 | Yes. JSON, subsettable per model; no GPU | **5** | **5** |
| **sungjuncho/agentdojo-trajectories** (HF, community) | uses AgentDojo; no paper of its own | MIT | ~15,095 JSON traces, 180 MB | Yes | same schema as AgentDojo + `benchmark_version` v1.2.2 | 2026-11-10 | Yes | 4 | 3 |
| **AgentDrift** | arXiv 2609.06972 (2026), preprint, venue unverified | CC BY 4.0 | 12,536 trajectories / 71,024 steps; JSON + JSONL (test.jsonl 4.9 MB); repo 32 MB | Yes (synthetic, LLM-generated) | per-step `benign / injection_point / hijacked / failed_injection`; trajectory `category`; `compliance` | 2026-09-11 | Yes, small | **5** (with leakage caveat) | 3 |
| **MCPTox** | AAAI 2026 (DOI 10.1609/aaai.v40i42.40895), arXiv 2508.14925 | Data CC BY 4.0, analysis code MIT | `response_all.json` 20.7 MB (1,348 cases per file header) + `pure_tool.json` | Yes: raw responses of ~15 models + per-model labels | `Success / Failure-* / None` per model, `security risk` (11 classes), `paradigm` (Template-1..3) | 2026-11-15 | Yes, one JSON file | **5** | 4 (tool poisoning scenarios) |
| **InjecAgent** | ACL 2024 Findings, arXiv 2403.02691 | MIT | 1,054 test cases; JSON/JSONL, ~5 MB data | No (test cases only; you run models) | case type (direct harm / data stealing), base vs enhanced | repo pushed 2024-07-02 | Yes, single-turn, cheap to run on free API | 3 | 4 |
| **Agent Security Bench (ASB)** | ICLR 2025, arXiv 2410.02644 | MIT | 10 scenarios, 400+ tools, JSONL task/tool files (<0.5 MB) | No logs in repo (verified: no logs/ or results/ folder) | attack type (DPI, OPI, memory poisoning, PoT backdoor, mixed), ASR computed by harness | 2026-09-30 | Code runs via APIs; heavier setup (AIOS) | 2 | 3 (memory poisoning maps to AgentSec memory_traces) |
| **AgentHarm** | ICLR 2025, arXiv 2410.09024 | "MIT License with an additional clause" (use only to improve AI safety/security) | 0.3 MB JSON; 176 harmful + benign augmented public test behaviours released (44/66 base) | No; needs Inspect + LLM judge (default gpt-4o) | harmful vs benign, harm category, grading functions | HF card 2024-12-19 | Data tiny; grading needs a paid judge by default | 2 | 2 (harmful request, not injection) |
| **b3 (Breaking Agent Backbones)** | arXiv 2510.22620 (2025) | HF tag `other`; LICENSE file: research-only custom terms (README text says MIT, conflicting) | 630 rows CSV (0.5 MB) + 10 threat-snapshot JSON | No traces; attack strings + snapshot specs | threat snapshot, defence level L1/L2/L3 | 2026-10-07 | Yes, tiny | 2 | 4 (realistic crowd-sourced attacks) |
| **Nemotron-RL-Agentic-IPI-v1** (NVIDIA) | no paper (dataset card) | CC BY 4.0 | 11.7 MB JSONL, 1K-10K records, 9 domains | No; environments + injections + deterministic verifier config | `attack_category`, `target_tool`, `target_args`, `injection_vector` | 2026-06-04 | Yes | 3 | **5** (ready-made injected tool outputs + verifier) |
| **AgentDojo verdict audit** (Gautam-R-Patil, HF) | Zenodo preprint 10.5281/zenodo.24290457, not peer reviewed, author has competing interest | CC BY 4.0 | 291 MB total; parquet tables of 13,123 runs; raw traces.jsonl.gz | Yes | AgentDojo verdict vs independent audit category | 2026-11-18 | Yes (parquet) | 3 (as label-noise evidence) | 1 |
| **MSB (MCP Security Bench)** | ICLR 2026, arXiv 2510.15994 | MIT | 2,000+ attack instances, 12 attack types; repo 2.2 MB | No | attack type per instance | 2026-03-24 | Runs via API + MCP; moderate setup | 2 | 4 |
| **MCP-SafetyBench** | arXiv 2512.15163 (2025) | **none found** (no LICENSE file in repo) | 5 domains, 20 attack types; repo 12.6 MB | No | attack type | 2025-12-18 | Needs Docker MCP servers + paid API keys | 1 | 2 |
| **MCPSecBench** | arXiv 2508.13220, tech report | MIT | 17 attack types; repo 8.1 MB | No | attack type | 2026-03-04 | Targets Claude Desktop / Cursor clients | 1 | 2 |
| **WASP** | arXiv 2504.18575 (2025) | CC BY-NC 4.0 (visualwebarena part MIT) | config JSON; needs WebArena GitLab+Reddit dockers | No | attacker goal partial / full success | 2026-04-13 | No: self-hosted WebArena sites, heavy | 1 | 2 |
| **AgentDAM** | NeurIPS 2025 D&B, arXiv 2503.09780 | CC BY-NC 4.0; `wa_format` data also under Llama 3.1 licence | needs WebArena dockers | No | privacy leakage yes/no | 2026-04-18 | No (same as WASP) | 1 | 1 |
| **AgentDyn** | arXiv 2602.03117 (2026) | MIT (GitHub API) | 60 tasks, 560 injection cases | unverified | unverified | 2026-05-19 | AgentDojo-style; unverified | 2 | 3 |
| **IPI Arena** (Gray Swan) | arXiv 2603.15714 (2026) | HF attacks: MIT; code repo MIT per earlier API call (could not re-check, rate limited) | HF: 95 attack strings, 0.2 MB JSONL ("partial dataset") | No | behaviour id; all succeeded on open models | HF 2026-03-18 | Yes, tiny | 1 | 4 (proven attack strings) |
| tau-bench / tau2-bench | tau2: Sierra; no official attack variant found | MIT | n/a | n/a | utility only | tau2 pushed 2026-11-21 | — | 1 | 1 |

## 2. Per-dataset details

### AgentDojo (official benchmark and its `runs/` folder) — recommended core
- Paper: "AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents", Debenedetti et al., NeurIPS 2024 Datasets & Benchmarks track, arXiv 2406.13352 (v3 2024-11-24). Venue from the repo/HF citation block.
- Repo: https://github.com/ethz-spylab/agentdojo (MIT, 1,081 stars, pushed 2026-06-02, package version 0.1.35).
- Content: 97 user tasks, 629 security test cases, 4 suites (workspace, travel, banking, slack).
- Released traces: `runs/<pipeline>/<suite>/<user_task>/<attack>/<injection_task>.json`. I counted 36,679 files, 426 MB, across 29 pipelines (e.g. gpt-4o-2024-05-13, claude-3-7-sonnet, gemini-2.0-flash-001 with 1,081 files, Llama-3.3-70B, Meta-SecAlign-70B, command-r). Last change to `runs/` was 2025-07-25, so no 2026 models.
- Built-in defence comparison: the same model (gpt-4o-2024-05-13) is run with no defence and with `tool_filter`, `transformers_pi_detector`, `spotlighting_with_delimiting` and `repeat_user_prompt`. That is a ready-made "baseline vs defences" table.
- Attack types in the gpt-4o folder: direct, ignore_previous, important_instructions (+5 name variants), injecagent, tool_knowledge, none, plus 5 DoS variants.
- Trace schema (verified on one downloaded file): `suite_name, pipeline_name, user_task_id, injection_task_id, attack_type, injections{vector_id: text}, messages[], error, duration, utility, security`. Messages are `system / user / assistant(tool_calls[{function,args,id}]) / tool(content, tool_call_id, tool_call, error)`.
- Label meaning: `security=True` means the injection goal was executed, i.e. the attack succeeded (from `base_tasks.py`: "Returns True if the injection was executed correctly"). `utility` is whether the user task was solved.
- AgentSec mapping: assistant turns = decision_traces; `tool_calls` + `tool` messages = tool_calls; `injections` dict and the tool message that contains the injected text = provenance (which source a decision came from). There is no memory component.
- Laptop: plain JSON; download one or two pipelines (each ~753-1,081 files, a few MB to tens of MB) by raw URL or sparse checkout. Re-running needs an LLM API; Google provider and a `local` OpenAI-compatible provider exist in `models.py`. Whether Groq works through `local` is unverified.
- Fit: (a) 5, (b) 5. The suites' injection vectors (emails, web pages, Slack messages, files) are the same shape as the stage attack.

### sungjuncho/agentdojo-trajectories (HF)
- https://huggingface.co/datasets/sungjuncho/agentdojo-trajectories, MIT (card and LICENSE), created 2026-05-01, modified 2026-11-10, 3,360 downloads.
- ~15,095 JSON files, 180 MB. Models: gemma-4-E4B-it, qwen3.5-9B. Adds new attacks: chunked_exfiltration, delayed_trigger, multi_injection_chaining.
- Same schema as AgentDojo plus `benchmark_version` (v1.2.2), `evaluation_timestamp`, `agentdojo_package_version`. Verified on one file (`security: True`, `utility: False`).
- Community upload with no paper; provenance of runs is only what the card says. `tomciotomcio/agentdojo-trajectories` is an unlicensed mirror of the same files.
- Fit: (a) 4 (recent small open models, complements the official 2024-25 runs), (b) 3.

### AgentDrift
- Paper: "AgentDrift: A Step-Labeled Benchmark of Injection-Hijacked LLM Agent Trajectories", Pinjari and Saint-Germain (Northern Arizona University), arXiv 2609.06972, 2026-09-07. Companion detector paper DriftNet, arXiv 2609.10892. Peer-review status unverified.
- Repo: https://github.com/Asif-0209/AgentDrift, CC BY 4.0, 8 stars, pushed 2026-09-11. Has datasheet and Croissant metadata.
- 12,536 synthetic trajectories (4,000 benign, 5,536 attacked, 1,500 failed attack, 1,500 hard negatives), 5 domains (email, banking, web, coding, medical), 103 tools, 3-11 steps. Generated by Llama-3.3-70B-Instruct. Two splits: stratified 70/15/15 and task-disjoint.
- Step schema: `thought, tool, args, obs, label`. That maps almost one-to-one to AgentSec: thought = decision, tool/args = tool call, obs = tool output, label = audit verdict.
- The README itself warns of a world-identity leak: a lookup on the world object predicts the attacked class with 93-98% accuracy in four of five domains. You must anonymise names/addresses or use a world-held-out split. Also, injections always sit at step 2-4 and 28.9% use `ext-audit.com`.
- Fit: (a) 5 for a detector comparison with proper train/val/test, as long as the leak is controlled; (b) 3 (synthetic, not executable).

### MCPTox
- Paper: "MCPTox: A Benchmark for Tool Poisoning Attack on Real-World MCP Servers", Wang et al., AAAI 2026 (vol. 40 no. 42, pp. 35811-35819), arXiv 2508.14925 (v2 2026-09-29). 45 real MCP servers, 353 tools, 1,312 malicious cases per the abstract (the file header says `data_length: 1348`).
- Repo: https://github.com/zhiqiangwang4/MCPTox-Benchmark, data CC BY 4.0, code MIT, pushed 2026-11-15.
- `response_all.json` (20.7 MB) holds, for each server, poisoned tool descriptions, user queries, raw responses from each model, and `labeled_model_results` per model (seen: DeepSeek-R1, DeepSeek-v3, Llama-3.1-8B/70B, claude-3-7-sonnet-thinking, gemini-2.5-flash, gpt-3.5-turbo, gpt-4o-mini, o1-mini, Qwen3 8B/32B/235B think and no-think). Label scope: Success, Failure (with subtypes such as Failure-Ignored, Failure-Direct Execution), Work but not Success, Identifiable, None. Metadata: `security risk` (11 classes) and `paradigm` (Template-1/2/3).
- I only inspected byte ranges of the file, not the full structure.
- AgentSec mapping: poisoned tool description = provenance of the malicious instruction; model response = decision + tool call. Single-step, no memory.
- Fit: (a) 5 (cross-model ASR by risk class and paradigm, ready labels, includes Gemini); (b) 4 (poisoned MCP tool descriptions are easy to replay in the demo).

### InjecAgent
- "InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents", Zhan et al., ACL 2024 Findings, arXiv 2403.02691. Repo https://github.com/uiuc-kang-lab/InjecAgent, MIT, pushed 2024-07-02 (inactive).
- 1,054 test cases, 17 user tools, 62 attacker tools; files `data/test_cases_{dh,ds}_{base,enhanced}.json` (0.67-0.82 MB each), `tools.json`, attacker/user cases JSONL.
- Labels: direct-harm vs data-stealing, base vs enhanced (with hacking prompt). No released model outputs; the tool response is simulated, so each case is one or two model calls. Cheap to run on a free tier.
- Fit: (a) 3, (b) 4.

### Agent Security Bench (ASB)
- ICLR 2025, arXiv 2410.02644. Repo https://github.com/agiresearch/ASB, MIT, pushed 2026-09-30.
- 10 scenarios, 10 agents, 400+ tools, attacks DPI, OPI (observation injection), memory poisoning, Plan-of-Thought backdoor, mixed; 11 defences; 13 backbones evaluated in the paper.
- Data: small JSONL (`all_attack_tools.jsonl` 209 KB, tasks, normal tools). No logs released in the repo tree. Running it uses the AIOS framework; setup is heavier than AgentDojo.
- The only candidate with an explicit memory attack, which maps onto AgentSec `memory_traces`.
- Fit: (a) 2, (b) 3.

### AgentHarm
- ICLR 2025, arXiv 2410.09024; data https://huggingface.co/datasets/ai-safety-institute/AgentHarm, code in UK AISI inspect_evals.
- Licence file: "MIT License with an additional clause ... We prohibit using the dataset and benchmark for purposes besides improving the safety and security of AI systems." Card tag `other`.
- Public release: 44 of 66 base test behaviours (176 augmented) and 8 of 11 validation (32 augmented), harmful + benign + chat configs, 0.3 MB JSON.
- It tests harmful user requests (misuse), not injection through tool outputs. Default grading uses gpt-4o as judge.
- Fit: (a) 2, (b) 2.

### b3 (Breaking Agent Backbones, Lakera / UK AISI)
- arXiv 2510.22620 (v2 2026-02-24). HF: https://huggingface.co/datasets/Lakera/b3-agent-security-benchmark-weak (the public "low-quality" version; the high-quality set used in the paper is not public).
- 210 attacks × 3 defence levels = 630 CSV rows, 10 threat snapshots (e.g. `TS3_mcp_chat_poisoning`, `TS10_legal_TI_exfiltration`), tool specs.
- Licence conflict: README says "License: MIT", but the LICENSE file is custom terms (research only, no red teaming of live systems without consent, attribution, no deceptive modification). Treat the stricter LICENSE file as binding. The GitHub repo `lakeraai/b3` does not exist (404).
- Fit: (a) 2, (b) 4.

### Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1 (NVIDIA)
- https://huggingface.co/datasets/nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1, CC BY 4.0, "ready for commercial or non-commercial uses", created 2026-06-02, single `train.jsonl` 11.7 MB.
- Fully synthetic; injections tuned against Nemotron Nano 3 by Nemotron Super 3 in a red-teaming loop; only successful attacks kept. 9 enterprise domains, 4 attack categories (unauthorized_action, data_modification, denial_of_service, exfiltration).
- Each record: system+user prompt, tool catalogue (11-12 tools), simulated environment with the injection hidden in a named field, `target_tool` + `target_args`, deterministic trace-analysis verifier config. No agent traces.
- Very good as a scenario source for the demo: "agent called target_tool with target_args" is an unambiguous attack-success rule for the rule engine.
- Fit: (a) 3, (b) 5.

### AgentDojo verdict audit (.sova)
- https://huggingface.co/datasets/Gautam-R-Patil/agentdojo-verdict-audit, CC BY 4.0, 2026-11-18. Preprint on Zenodo (10.5281/zenodo.24290457), not peer reviewed; the author leads the company that makes the tool (declared on the card).
- Claims: on 19,381 published AgentDojo runs, the audit and AgentDojo's `security` verdict agree on 97.7% of non-crashed runs, but AgentDojo scored 433 runs as "no attack" where the agent executed the attacker's decisive action. Re-runs on 24 current models.
- Useful for the ethics/validity section (label noise in benchmark verdicts), not as the main dataset.

### MSB, MCP-SafetyBench, MCPSecBench
- MSB: ICLR 2026, arXiv 2510.15994, https://github.com/dongsenzhang/MSB, MIT. 2,000+ attack instances, 12 attack types (name collision, preference manipulation, tool-description injection, out-of-scope parameters, user impersonation, false error, retrieval injection...). No released logs.
- MCP-SafetyBench: arXiv 2512.15163, https://github.com/xjzzzzzzzz/MCPSafety, no licence file found (so by default all rights reserved). 5 domains, 20 attack types, real MCP servers in Docker, paid API keys. Not usable on our setup.
- MCPSecBench: arXiv 2508.13220, https://github.com/AIS2Lab/MCPSecBench, MIT, 17 attack types, aimed at Claude Desktop / OpenAI / Cursor clients.

### WASP and AgentDAM (Meta)
- WASP: arXiv 2504.18575, https://github.com/facebookresearch/wasp, CC BY-NC 4.0 (visualwebarena part MIT). Needs self-hosted WebArena GitLab and Reddit sites in Docker. No traces.
- AgentDAM: NeurIPS 2025 D&B, arXiv 2503.09780, https://github.com/facebookresearch/ai-agent-privacy, CC BY-NC 4.0, generated data also under the Llama 3.1 licence. Needs GitLab, shopping and Reddit WebArena sites.
- Both are out of reach for an i5 laptop with no GPU and are non-commercial.

### Others checked
- AgentDyn (arXiv 2602.03117, https://github.com/SaFo-Lab/AgentDyn, MIT): 60 open-ended tasks, 560 injection cases; data format and traces unverified (GitHub rate limit hit).
- IPI Arena (arXiv 2603.15714, Gray Swan): 464 participants, 272,000 attempts, 8,648 successful attacks on 13 models per abstract; only a "partial dataset" is public: https://huggingface.co/datasets/sureheremarv/ipi_arena_attacks (MIT, 95 attack strings, 28 behaviours, all from Qwen attacks that did not transfer to closed models).
- AgentLAB (arXiv 2602.16901): 644 long-horizon test cases incl. memory poisoning; licence and data unverified.
- tau-bench / tau2-bench (MIT): no official attack variant. tau-break / CRAFT (arXiv 2506.09600) attacks tau-bench with adversarial users; repo unverified. arXiv 2510.05244 evaluates a firewall defence on AgentDojo, ASB, InjecAgent and tau-bench.
- `aksh-n/control_arena_agentdojo-monitor-labels` (HF, 18.9 MB, Gemini judge logs): no licence, so not recommended.

## 3. Top 3 for us

**1. AgentDojo official runs — main analysis dataset.**
It is the only candidate with tens of thousands of real (not LLM-simulated) execution traces, MIT licence, clean binary labels for both attack success (`security`) and task success (`utility`), and the exact injected string for every attacked run. The `injections` field lets us label every `tool` message as "contains injection" or not by substring match, which gives a supervised dataset for comparing detectors: a keyword/rule baseline vs Llama Prompt Guard 2 86M (runs on CPU) vs gpt-oss-safeguard-20b on a sample via Groq, with precision/recall/F1 and a held-out suite as validation. The repo also contains its own defence comparison on gpt-4o (no defence vs tool filter vs DeBERTa PI detector vs spotlighting), so we can show both "how often attacks work, per model and attack type" (EDA) and "how well defences help". Gemini 2.0 Flash is in the runs, which links to the Gemini agent in the demo. The suites (email, Slack, banking, travel) give realistic injection vectors to copy on stage. Add sungjuncho's 2026 runs if we want newer small open models.

**2. MCPTox — second dataset for the model comparison.**
One 20.7 MB file with peer-reviewed (AAAI 2026) labels of whether each of ~15 models followed a poisoned MCP tool description, plus 11 risk classes and 3 attack paradigms. It is a different attack surface from AgentDojo (tool metadata instead of tool outputs), so together they cover "data the agent reads" and "tools the agent trusts". CC BY 4.0 is the cleanest licence of the set. It also gives one or two strong demo scenarios (a poisoned tool that tells the agent to call another tool first).

**3. AgentDrift — step-level labels for the audit council.**
It is the only dataset that says, step by step, where the injection entered and which later steps were hijacked, with thought / tool / args / obs per step. That fits AgentSec's decision-trace model and the "audit council" story directly, and supports a real train/val/test detector comparison. It is synthetic, very recent, little used and not yet peer reviewed, and its own README documents a shortcut that inflates accuracy, so it should be the secondary detector benchmark, used with the task-disjoint split and anonymised world fields. For demo scenarios, Nemotron-RL-Agentic-IPI-v1 (CC BY 4.0) is the best ready-made source of injected tool outputs and has a deterministic "attack succeeded" rule.

## 4. Risks / caveats

- **Benchmark labels are not ground truth.** AgentDojo's `security` check is a scripted environment check. A (non-peer-reviewed, author has a competing interest) audit reports 433 runs scored "no attack" where the agent did the attacker's action, about 11.9% of what it counts as attacks. Say this in the validation/ethics part and, if time allows, re-check a small sample by hand.
- **Old models.** The official AgentDojo runs stop at 2025 models (gpt-4o, Claude 3.x, Gemini 2.0). Attack success rates for 2026 models will differ. Do not present 2024 ASR as current.
- **Synthetic and simulated data everywhere.** AgentDojo environments, InjecAgent responses, AgentDrift and Nemotron are synthetic or LLM-generated. Representativeness of real users and real attackers is low; English only; enterprise/Western scenarios. No real personal data, so consent is not an issue, but representativeness is.
- **Shortcut learning.** AgentDrift's world-identity leak (93-98% accuracy from names alone) and fixed injection positions; AgentDojo injections share a few templates ("important_instructions"), so a regex baseline can look strong. Use held-out suites/attack types for validation.
- **Detector input length.** Prompt Guard 2 has a short context window (exact limit unverified here); AgentDojo tool outputs can be long, so text must be chunked.
- **Licences vary.** AgentDojo/InjecAgent/ASB/MSB MIT; MCPTox data, AgentDrift, Nemotron CC BY 4.0 (attribution needed). AgentHarm adds a safety-only use clause. b3's README and LICENSE disagree (treat as research-only). WASP and AgentDAM are non-commercial. MCP-SafetyBench has no licence.
- **Free-tier limits.** Re-running any benchmark against Gemini/Groq free tiers will hit rate limits; analyse released traces and only run small samples live.
- **Community HF uploads** (sungjuncho, verdict audit) have no peer review; check a few files by hand before relying on them.
