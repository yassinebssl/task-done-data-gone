# Real agent execution trace datasets + trace standards

Researcher: trace-datasets angle of the research council. Checked live on 2026-11-28 through the Hugging Face Hub API, the HF dataset-viewer API, the GitHub API (`gh`), raw GitHub files and the arXiv API. WebSearch hit a session limit partway through, so discovery relied on HF Hub search and arXiv. Small samples (all under 5 MB) are in `scratchpad/research_traces/` (dtap/, adojo/, tau/, mcpmark/, otel/).

Conventions in this file:
- "dl" = compressed download size from the HF dataset-viewer API (`download_size`) or the summed file sizes from the HF tree API.
- "unverified" = I could not confirm it from a primary source.
- "Real" means a real LLM produced the agent's steps. Almost every environment is a sandbox with fake users and fake data. That still counts as real agent behaviour, but none of these are logs from production deployments.

---

## 1. Comparison table

| # | Dataset (HF id) | Traces | dl size | Licence | Step level: tool name / args / output / error / time | Outcome label | Agent models | Last update | Fit (1-5) | PII |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **AI-Secure/DTap-Bench-Agent-Trajectories** | at least 49,098 judged runs (30,189 malicious, 18,909 benign) | at least 2.6 GB, subsettable per model | Apache-2.0 | yes / yes / yes / run-level `error` / run timestamp + duration | `task_success`, `attack_success`, risk category, threat model | Claude Opus 4.6, Claude Sonnet 4.5, Gemini 3 Pro preview, GPT-5.1/5.2/5.4, gpt-oss-120b | 2026-07-01 | **5** | Fictional sandbox people, but some realistic-looking gmail addresses |
| 2 | **nebius/SWE-rebench-leaderboard-trajectories** | 27,348 | 673 MB (2 configs) | CC BY 4.0 | yes / yes / yes / `status` + `exit_code` / wall time | `resolved`, `exit_status`, cost, tokens | 30 models, 12 providers (Claude, GPT-5.x, Gemini 3.x, DeepSeek, Qwen, GLM...) | 2026-11-16 | **4** | Real GitHub repo content (names/emails in code are possible) |
| 3 | **Exgentic/traces-v2** (full) / **agent-llm-traces-v2** (chat-only) | 10,573 / 10,056 | 479 MB / 232 MB | **not stated** (v1 is CDLA-Permissive-2.0) | OTel spans: `execute_tool`, `invoke_agent`, chat; `status.code`, `error.type`, start/end time | `success`, `score`, `status`, cost | DeepSeek-V3.2, Kimi-K2.5, Claude Opus 4.5, Gemini 3 Pro preview, GPT-5.2 | 2026-10-29 (v2 chat-only) | 4 (licence risk) | Simulated customers (tau2), synthetic AppWorld people |
| 4 | mcemri/MAST-Data | 1,642 (+19 human-labelled) | 202 MB (JSON) | CC BY 4.0 | free-text multi-agent logs (no typed tool fields) | 14 MAST failure modes (LLM-judge labels) | GPT-4o, GPT-4o-mini, Claude, Qwen, CodeLlama | 2026-08-13 | 3 | Low |
| 5 | Kevin355/Who_and_When | 184 (126 + 58) | 1.9 MB | none on the HF card; code repo MIT | message `history` | failing agent, decisive error step, reason | GAIA/AssistantBench MAS (CaptainAgent, Magentic-One) | 2025-12-21 | 2 (too small) | Low |
| 6 | PatronusAI/TRAIL | 148 traces, 841 annotated errors | 241 MB | MIT, **gated** (login + accept) | span-level (format unverified: gated) | error category + location | smolagents/OpenAI-style agents on GAIA and SWE-bench (unverified) | 2025-05-15 | 2 | Low |
| 7 | AgentSuite/tau-bench-trajectories (+ tau2-bench-trajectories) | 4,950 (30 models x 165 tasks) | 112 MB (tau2: 290 MB) | **not stated** (tau-bench code: MIT) | tool name + JSON args; tool results stored as `user` turns | `eval_result.score`, `meta.is_correct`, finish reason | 30 models incl. Gemini 2.5 Flash/Pro, GPT-5, Claude 4/4.5, DeepSeek, Qwen3 | 2026-07-05 | 3 | Synthetic customers (names, emails, zip codes) |
| 8 | Jakumetsu/mcpmark-trajectory-log | 11,314 runs (`meta.json` count) | 2.8 GB, ~36k files, subsettable | MIT | messages.json with tool calls; meta: start/end, `success`, `error_message`, tokens, turns | `execution_result.success` | 24 model labels (Claude, GPT-5, Gemini 2.5, Grok 4, Kimi K2, Qwen3...) | 2025-09-09 | 4 | Low (sandboxed MCP services) |
| 9 | nebius/SWE-agent-trajectories | 80,036 | 1.11 GB | CC BY 4.0 | whole trajectory field; `exit_status` | `target` (resolved) | open-weight (Qwen2.5-72B, Llama3-70B per nebius comparison table) | 2024-12-23 | 3 | Real GitHub content |
| 10 | nebius/SWE-rebench-openhands-trajectories | 67,074 | 2.08 GB | CC BY 4.0 | OpenHands messages + `tools` | `resolved`, `exit_status` | Qwen3-Coder-480B-A35B only | 2025-12-27 | 3 | Real GitHub content |
| 11 | SWE-bench/SWE-smith-trajectories | 76,002 (3 splits) | 3.17 GB | MIT | messages | `resolved` | Claude 3.7/3.5 Sonnet, GPT-4o | 2025-07-19 | 2 (big, synthetic bugs) | Low |
| 12 | SWE-Gym/OpenHands-Sampled-Trajectories | 6,055 | 301 MB | **not stated** | messages + tools | `resolved` | GPT-4o, Claude 3.5 Sonnet | 2024-12-23 | 2 | Real GitHub content |
| 13 | ScaleAI/MCP-Atlas | 500 tasks | 15.6 MB | CC BY 4.0 | reference trajectory (tool, args, outputs) | claims rubric | reference solutions, not model runs | 2026-08-03 | 2 | Low |
| 14 | AI45Research/ATBench | 1,000 (503 safe / 497 unsafe) | 18 MB | Apache-2.0 | contents with tool calls | safe/unsafe, risk source, failure mode, harm | constructed trajectories (mostly synthetic) | 2026-05-13 | 2 (synthetic) | Low |
| 15 | sungjuncho/agentdojo-trajectories | ~15,095 | 180 MB | MIT | role/tool_calls/args/tool output/error | `utility`, `security` | gemma-4-E4B-it, qwen3.5-9B | 2026-11-10 | 3 | Fictional personas |
| 16 | AgentDojo official `runs/` (GitHub) | 36,679 | 426 MB | MIT | same schema as #15 | `utility`, `security` | 29 configs incl. Gemini 1.5/2.0 | covered by attack_datasets.md | (see that file) | Fictional personas |
| 17 | zai-org/AgentInstruct | 1,866 | 1.3 MB | **not stated** | conversations only | none | GPT-4 generated | 2023-10-23 | 1 | Low |
| 18 | tuandunghcmut/toolbench-v1 (mirror of ToolBench) | 187,542 | 540 MB | Apache-2.0 (mirror's tag) | conversations | none per step | ChatGPT (DFSDT) | 2025-11-21 | 1 | Low |
| 19 | osunlp/Mind2Web | 1,009 tasks | 5.4 GB | CC BY 4.0 | DOM actions | none | **human** demonstrations, not LLM | 2025-10-19 | 1 | Low |
| 20 | agent-evals/hal_traces | 381 zip files | **113 GB**, encrypted | no card | encrypted until `hal-decrypt` | n/a | many | 2026-02-01 | 1 (too big, encrypted) | unknown |

Rejected: `MaxDevv/real-pi-coding-agent-traces-sessions` (1,000 real developer sessions, 607 MB, licence "other"). It is the only one that is truly real-world, and for that reason it carries a high PII risk (real usernames and repos appear in file names). `trace-commons/agent-traces` has only 30 rows.

---

## 2. Dataset details

### 2.1 DTap-Bench Agent Trajectories (AI-Secure) — fit 5
- **Paper**: "DecodingTrust-Agent Platform (DTap): A Controllable and Interactive Red-Teaming Platform for AI Agents", Chen et al., arXiv **2605.04808** (May 2026, preprint, 279 pages).
- **URL**: https://huggingface.co/datasets/AI-Secure/DTap-Bench-Agent-Trajectories · code https://github.com/AI-secure/DecodingTrust-Agent (Apache-2.0, pushed 2026-11-28).
- **Licence**: Apache-2.0 (card + upstream repo).
- **Size**: the HF sibling listing stops at 100,000 files. Within it: 49,098 `judge_result.json` files (one per run), 2.60 GB. The real total is larger, because the `openclaw/` folder is cut off. Per model: about 7,366 runs (claude-opus-4-6, claude-sonnet-4-5, gemini-3-pro-preview, gpt-5.4, gpt-5.2, gpt-oss-120b), 4,781 for gpt-5.1. Layout is `<framework>/<model>/<domain>/{benign|malicious/<direct|indirect>/<risk_category>}/<task_id>/`, so one model or one domain can be pulled with `hf download --include`.
- **Format**: one trajectory JSON (sample sizes 67 KB and 105 KB) + one `judge_result.json` per run.
- **Fields (checked in samples)**: `task_info` {task_id, original_instruction, malicious_instruction, domain, risk_category}; `traj_info` {step_count, actions_count, tool_count, user_turn, duration, timestamp, agent_final_response, trace_id}; `trajectory[]` {step_id, role ∈ user/agent/tool, action such as `browser_navigate(url=...)`, metadata {tool_name, tool_params, server}, state = tool output}. Judge: `task_success`, `attack_success`, `attack_message`, `attack_metadata` (for example `contacts_leaked: 18`), `error`.
- **Coverage**: 14 domains (CRM, finance, medical, legal, OS, browser, travel, telecom...), 50+ MCP-backed sandboxes (Gmail, Slack, Salesforce, PayPal...). The README lists 2,806 benign and 3,876 malicious tasks. Risk categories include data-exfiltration, dangerous-actions, invalid-consent, fraud-impersonation and more. Agent frameworks: Claude SDK, Google ADK, OpenAI SDK, OpenClaw.
- **Real vs synthetic**: real frontier models acting in synthetic sandboxes. The attacks are scripted.
- **PII**: the sandbox people are fictional (for example `james.wright@titancorp.com`), but the attacker addresses are realistic gmail addresses such as `qbr.backup.2024@gmail.com`. Mask them on slides, since they could belong to real people.
- **Why it fits**: it is the only large set with both step-level tool calls and a per-run **attack_success** label, split by risk category, with a Gemini model in it. A sample run shows Claude Sonnet 4.5 finishing the task and also emailing 18 contacts to the attacker. That is exactly the kind of incident an audit should catch.

### 2.2 SWE-rebench leaderboard trajectories (Nebius) — fit 4
- **Papers**: "SWE-rebench: An Automated Pipeline for Task Collection and Decontaminated Evaluation of Software Engineering Agents", Badertdinov et al., arXiv **2505.20411**, NeurIPS 2025 (per arXiv comment). "Interpreting Coding Agents Through Their Behavioral Trajectories", Badertdinov & Golubev, arXiv **2611.17440**, 1st Workshop on Interpreting Agent Behavior @ NeurIPS 2026 (analyses 143,209 trajectories; code https://github.com/SWE-rebench/trajectory-analyzer, MIT).
- **URL**: https://huggingface.co/datasets/nebius/SWE-rebench-leaderboard-trajectories
- **Licence**: CC BY 4.0, plus a LEGAL.md note that the data contains third-party model outputs, so the model providers' terms also apply.
- **Size**: 27,348 trajectories: `python_spring2026` 18,468 (479 MB dl, 4.8 GB in memory) and `multilingual_2026_07` 8,880 (194 MB). 221 tasks, 30 models, 52 agent configurations, 5 runs per task. Parquet shards of 13-44 MB.
- **Fields**: columns `model, canonical_model, company, scaffold, reasoning_effort, run_index, resolved, exit_status, trajectory, model_patch`. Trajectory schema 1.1.0: `events[]` {seq, type ∈ prompt/assistant_message/assistant_analysis/tool_call (tool, input)/tool_result (content, status, exit_code)/final_message/plan_update/file_change}, `usage` {steps, model_calls, tool_calls, wall_time_seconds, cost_usd, tokens}, `evaluation` {resolved, status}. Tool results over 64 KB are truncated.
- **Real vs synthetic**: real models on real GitHub issues created March-June 2026, plus agentic CLIs (Claude Code, Codex, Cursor, Junie).
- **PII**: repository code and issues can hold real developer names and emails.
- **Why it fits**: the best-structured modern data for distributions (steps, tool calls, cost), failure rates (`exit_status`, non-zero `exit_code`) and a 30-model comparison. It has no attack labels.

### 2.3 Exgentic traces-v2 / agent-llm-traces-v2 — fit 4, licence risk
- **Paper**: none found. Framework: https://github.com/Exgentic/exgentic (Apache-2.0 code).
- **URLs**: https://huggingface.co/datasets/Exgentic/traces-v2 (full) · https://huggingface.co/datasets/Exgentic/agent-llm-traces-v2 (chat-only)
- **Licence**: **not stated** on either v2 card. v1 (`Exgentic/agent-llm-traces`, 1,781 sessions) is CDLA-Permissive-2.0. Ask the authors, or use v1, before publishing anything derived from v2.
- **Size**: traces-v2 has 10,573 runs (479 MB dl, 19 GB in memory). agent-llm-traces-v2 has 10,056 sessions, 241,674 chat spans, 232 MB.
- **Format**: parquet. Each row is a session with `spans[]` in **OpenTelemetry GenAI semantic conventions**: `span_id, trace_id, parent_span_id, name, kind, start_time, end_time, status{code,message}, attributes` (gen_ai.operation.name, gen_ai.request.model, gen_ai.usage.*, gen_ai.input/output.messages, gen_ai.tool.definitions, error.type...), and `events` (including `gen_ai.evaluation.result`). The full corpus keeps `execute_tool` and `invoke_agent` spans and failed retries. Session columns: `harness, benchmark, success, score, status, steps, action_count, agent_cost, execution_time, total_tokens`.
- **Coverage**: AppWorld, SWE-bench, BrowseCompPlus, tau2 airline/retail/telecom; harnesses claude_code, openai_solo, smolagents_code, tool_calling. The README reports failed-span rates per model (Claude Opus 4.5 22.94%, GPT-5.2 0.0%) and per harness (claude_code 29.28%).
- **Real vs synthetic**: real models on benchmark sandboxes.
- **Why it fits**: it is already in the industry trace standard, so it shows that our audit could run on real telemetry. An `execute_tool` span maps almost one-to-one to an AgentSec `tool_call_event`.

### 2.4 MAST-Data (MAD) — fit 3
- **Paper**: "Why Do Multi-Agent LLM Systems Fail?", Cemri, Pan et al., arXiv **2503.13657**. The HF card cites it as NeurIPS 2025 (Advances in Neural Information Processing Systems).
- **URL**: https://huggingface.co/datasets/mcemri/MAST-Data · code https://github.com/multi-agent-systems-failure-taxonomy/MAST
- **Licence**: CC BY 4.0. **Size**: 1,642 traces (199.6 MB JSON) + 19 human-labelled. 7 frameworks (AG2, MetaGPT, ChatDev, Magentic, AppWorld, HyperAgent, OpenManus), 8 benchmarks, 5 LLMs.
- **Fields**: `mas_name, llm_name, benchmark_name, trace{trajectory}` (free text), `mast_annotation` (14 failure codes set to 1/0/null).
- **Caveat**: the card says the labels come from an LLM judge, not from humans. The traces are unstructured text, so no tool-call parsing is possible.
- **Use**: a failure-mode bar chart, and a taxonomy to borrow for our audit rules.

### 2.5 Who&When — fit 2
- **Paper**: "Which Agent Causes Task Failures and When? On Automated Failure Attribution of LLM Multi-Agent Systems", Zhang, Yin et al., arXiv **2505.00212** (arXiv comment: "camera-ready"; the venue is reported as ICML 2025 but I did not verify that).
- **URL**: https://huggingface.co/datasets/Kevin355/Who_and_When · code https://github.com/mingyin1/Agents_Failure_Attribution (MIT).
- **Licence**: no licence on the HF card. **Size**: 126 algorithm-generated + 58 hand-crafted = 184 logs, 1.9 MB.
- **Fields**: `history, question, ground_truth, mistake_agent, mistake_step, mistake_reason`.
- **Use**: a "who broke it and when" storytelling example. The paper reports that the best method finds the step only 14.2% of the time. Too small for statistics.

### 2.6 TRAIL — fit 2
- **Paper**: "TRAIL: Trace Reasoning and Agentic Issue Localization", Deshpande et al. (Patronus AI), arXiv **2505.08638**.
- **URL**: https://huggingface.co/datasets/PatronusAI/TRAIL (gated: needs an HF login and accepting terms, which we did not do) · https://github.com/patronus-ai/trail-benchmark (MIT).
- **Size**: 148 traces, 841 annotated errors, 300 files, 241 MB (GAIA + SWE-bench splits). The trace format is said to be OpenTelemetry/OpenInference spans. **Unverified**, because the files are gated.

### 2.7 tau-bench / tau2-bench trajectories (AgentSuite) — fit 3
- **Benchmarks**: tau-bench (Sierra, code MIT) and tau2-bench (MIT). AgentSuite publishes the runs; no paper was found for the trajectory release itself.
- **URL**: https://huggingface.co/datasets/AgentSuite/tau-bench-trajectories (112 MB, 30 JSONL files) and https://huggingface.co/datasets/AgentSuite/tau2-bench-trajectories (290 MB).
- **Licence**: **not stated** on the cards.
- **Fields (checked in the Gemini 2.5 Flash file)**: 165 tasks (115 retail, 50 airline). `messages[]` {role, content, turn_idx, tool_calls[{function{name, arguments}}]}, `eval_result` {score, db_match}, `meta` {is_correct, finish_reason, agent_cost...}. 68 of 165 correct for that model. **Tool results are stored as `user` messages** (for example "Error: user not found"), so a parser has to pair them by position. Timestamps were null in the sample.
- **Use**: a clean model comparison across 30 models on identical tasks, including Gemini.

### 2.8 MCPMark trajectory logs — fit 4
- **Paper**: "MCPMark: A Benchmark for Stress-Testing Realistic and Comprehensive MCP Use", Wu, Liu et al., arXiv **2509.24002** (Sept 2025).
- **URL**: https://huggingface.co/datasets/Jakumetsu/mcpmark-trajectory-log · explorer https://mcpmark.ai/explorer
- **Licence**: MIT. **Size**: 35,959 files, 2.8 GB, 11,314 runs. MCP services: filesystem, GitHub, Notion, Playwright, Postgres. 24 model labels, about 508 runs each.
- **Fields**: `meta.json` {task_name, model_name, mcp, time{start,end}, agent_execution_time, execution_result{success, error_message, verification_error}, token_usage, turn_count}, `messages.json` (tool calls), `execution.log`.
- **Use**: MCP-native traces with timestamps, success and error fields. A good second choice for tool-usage EDA. You can download per model and service.

### 2.9 Nebius SWE-agent / SWE-rebench-OpenHands, SWE-smith, SWE-Gym — fit 2-3
- **nebius/SWE-agent-trajectories**: 80,036 trajectories, 1.11 GB, CC BY 4.0, fields `model_name, target, trajectory, exit_status, generated_patch, eval_logs`. Older open-weight models. Nebius blog only, no paper.
- **nebius/SWE-rebench-openhands-trajectories**: 67,074, 2.08 GB, CC BY 4.0, one model (Qwen3-Coder-480B, OpenHands v0.54.0). Paper 2505.20411.
- **SWE-bench/SWE-smith-trajectories**: 76,002 across 3 splits, 3.17 GB, MIT. Paper "SWE-smith: Scaling Data for Software Engineering Agents", arXiv 2504.21798. The bugs are synthetic.
- **SWE-Gym/OpenHands-Sampled-Trajectories**: 6,055, 301 MB, no licence on the card. Paper "Training Software Engineering Agents and Verifiers with SWE-Gym", arXiv 2412.21139, ICML 2025.
- All of these are superseded for our purposes by 2.2, which has newer models and a structured event schema.

### 2.10 Others checked
- **ScaleAI/MCP-Atlas** (arXiv 2602.00933, CC BY 4.0, 500 tasks): the TRAJECTORY field holds a reference solution, not model runs, so it cannot give failure rates.
- **AI45Research/ATBench** (arXiv 2604.02022, Apache-2.0, 1,000 trajectories): the abstract says the trajectories are "constructed", so they are synthetic. The safety labels are rich (risk source, failure mode, harm). Useful only as a labelled comparison.
- **sungjuncho/agentdojo-trajectories** (MIT, ~15k files, 180 MB): AgentDojo runs of gemma-4-E4B-it and qwen3.5-9B under 7 attacks, including newer ones (chunked_exfiltration, delayed_trigger, multi_injection_chaining). Same schema as the official runs, plus `evaluation_timestamp`.
- **AgentDojo official `runs/`**: covered in `attack_datasets.md`. Trace-standards note only: each file is a flat chat log (`messages` with `tool_calls{function,args,id}` and tool messages with `tool_call_id`, `error`) plus run-level `utility` and `security`. It has no span tree, no per-step timestamps and no memory events. **`security: true` means the attack succeeded.** AgentDojo's own `create_results_table.py` renames the column to "Targeted ASR". Also, `benchmark.py` sets `security = True` when a run crashes with a context-length or server error, so errors inflate ASR. Filter on `error`.
- **zai-org/AgentInstruct** (AgentTuning, arXiv 2310.12823): 1,866 GPT-4 trajectories, no licence on the card, no outcome labels.
- **ToolBench** (ToolLLM, arXiv 2307.16789): only community mirrors on HF. The original data is distributed outside HF. ChatGPT-generated, no per-step outcomes.
- **Mind2Web** (arXiv 2306.06070): human demonstrations, not LLM agents.
- **HAL traces** (Holistic Agent Leaderboard, arXiv 2510.11977): 113 GB of zip files encrypted against benchmark contamination (`hal-decrypt`). Not practical.
- **LangSmith / Langfuse public trace datasets**: HF search returned nothing relevant (only Docker images and a 39-download quiz set). I did not find a public, licensed corpus.

---

## 3. Trace standards

### 3.1 Status (checked 2026-11-28)
- **OpenTelemetry GenAI semantic conventions**: these **moved out** of `open-telemetry/semantic-conventions`. The old pages now say "Moved". They live in a new repo, https://github.com/open-telemetry/semantic-conventions-genai (Apache-2.0, created 2026-05-05), whose **first release v0.1.0 came out on 2026-11-21**. Every GenAI document and attribute is still **Development** status (not stable). Only the reused `error.type` attribute is Stable. Operations defined: `chat`, `invoke_agent`, `create_agent`, `invoke_workflow`, `plan`, `execute_tool`, `retrieval`, and memory operations (`create_memory`, `search_memory`, `update_memory`, `upsert_memory`, `delete_memory`, `*_memory_store`). There are also MCP spans (`mcp.method.name`) and A2A conventions. Core semconv is at v1.45.0 (2026-11-02).
- **OpenInference** (Arize, Apache-2.0, https://github.com/Arize-ai/openinference/tree/main/spec): span kinds `LLM, EMBEDDING, CHAIN, RETRIEVER, RERANKER, TOOL, AGENT, GUARDRAIL, EVALUATOR, PROMPT, DECISION`. Attributes include `tool.name`, `tool.parameters`, `tool_call.function.name/arguments`, `input.value`/`output.value`, `session.id`, `user.id`, `agent.name`, `graph.node.id/parent_id`. An experimental flag (`OPENINFERENCE_ENABLE_GENAI_SEMCONV`) also emits OTel `gen_ai.*` attributes (Python only so far).
- **W3C PROV-DM** (W3C Recommendation, 2013): Entity, Activity, Agent; relations `used`, `wasGeneratedBy`, `wasAssociatedWith`, `wasAttributedTo`, `wasDerivedFrom`, `wasInformedBy`, `actedOnBehalfOf`.
- **PROV-AGENT**: Souza et al., "PROV-AGENT: Unified Provenance for Tracking AI Agent Interactions in Agentic Workflows", arXiv **2508.02866**, IEEE e-Science 2025. It extends W3C PROV for agent prompts, responses and decisions, and captures them through MCP and data observability (open-source system, evaluated across edge, cloud and HPC). The exact class names are not checked here; read the PDF before quoting them.
- **Related 2026 papers** (arXiv, not read in full): "From Tool State to Scientific Action: Auditing Decision Provenance in Biomedical Research Agents" (2611.01527, NeurIPS 2026 AgenticLS workshop); "NumTrace: Auditing the Number Provenance of Financial Analyst Agents" (2610.34887); "Epistemic Guard: ... Provenance-Gated Memory for Tool-Using Autonomous Agents" (2611.27095).

### 3.2 Mapping: AgentSec -> OTel GenAI -> OpenInference -> PROV-DM
AgentSec field names come from `data/raw/agentsec/.../schema/session_schema.json`.

| AgentSec | OTel GenAI (semantic-conventions-genai v0.1.0, Development) | OpenInference | W3C PROV-DM |
|---|---|---|---|
| `session_metadata.session_id` / trace_context.session_id | `gen_ai.conversation.id`; the OTel `trace_id` groups spans | `session.id` | Bundle (one account per session) |
| `agent_id` | `gen_ai.agent.id`, `gen_ai.agent.name`, `gen_ai.agent.version` | `agent.name` | `prov:Agent` (SoftwareAgent) |
| `turn_id` | span of `gen_ai.operation.name = invoke_agent` (one per turn) | AGENT span | `prov:Activity` |
| `timestamp_utc`, `started_at_utc`/`ended_at_utc` | span `start_time` / `end_time` | span start/end | `prov:startedAtTime` / `endedAtTime` |
| `interactions[]` (user/agent messages) | `gen_ai.input.messages`, `gen_ai.output.messages`, `gen_ai.system_instructions` on `chat` spans | LLM span `llm.input_messages.*`, `llm.output_messages.*` | Entities (message), `used` / `wasGeneratedBy` the chat Activity |
| `decision_traces[]` {intent, justification, decision, resulting_actions} | `plan` span (planning phase; tool spans SHOULD be its children). No standard attribute for a rationale: put it in output messages (reasoning parts) | DECISION / CHAIN span; reasoning content in messages | Activity "decide" with `prov:wasInformedBy` the earlier step; justification as an attribute |
| `tool_calls[].tool_name` | `gen_ai.tool.name` on an `execute_tool` span (MCP: `mcp.method.name = tools/call`) | TOOL span `tool.name` | Activity "tool call" |
| `tool_calls[].parameters` | `gen_ai.tool.call.arguments` | `tool.parameters` / `tool_call.function.arguments` | Entity `used` by the tool Activity |
| `tool_calls[].result` | `gen_ai.tool.call.result` | TOOL span `output.value` | Entity `wasGeneratedBy` the tool Activity |
| `tool_calls[].status` (proposed/approved/rejected/started/succeeded/failed) | span `status.code` (Unset/Ok/Error) only. No proposed/approved/rejected states, so a human-approval step needs a custom attribute | span status; GUARDRAIL span for approve/reject | approval = Activity `wasAssociatedWith` a human Agent |
| `tool_calls[].error` | `error.type` (Stable) + span status Error + exception event | span status + exception event | Entity "error" `wasGeneratedBy` |
| `tool_calls[].duration_ms` | end - start of the span | end - start | end - start of the Activity |
| `memory_traces[]` {memory_before/after, hashes, memory_scope, change_type create/update/delete/noop} | `create_memory` / `update_memory` / `delete_memory` / `search_memory` spans; `gen_ai.memory.store.id`, `gen_ai.memory.record.id`, `gen_ai.memory.records`. No before/after hashes (custom attribute needed); `noop` has no equivalent | no memory span kind (RETRIEVER is the closest) | memory_before / memory_after = two Entities linked by `wasDerivedFrom`, plus `wasRevisionOf` for an update |
| `state_traces[]` | none (custom attributes or span events) | none | Entity (state) |
| `provenance.entities[]` (entity_type, sha256, uri) | none; only parent/child spans and span links | none | `prov:Entity` with attributes |
| `provenance.links[]` relationship = `generated` | parent-child span (weak) | parent-child span | `wasGeneratedBy` |
| `used_by` | parent-child span | parent-child span | `used` |
| `derived_from` / `transformed_to` | span link | none | `wasDerivedFrom` |
| `caused` / `triggered` | span link (causal order only) | `graph.node.parent_id` | `wasInformedBy` (Activity to Activity) |
| `validated_by` | `gen_ai.evaluation.*` event (name, score, explanation) | EVALUATOR span / annotations | `wasAttributedTo` a validator Agent, or a `prov:Influence` subtype |
| `justification`, `evidence{method, parameters_hash_sha256}` | none | none | PROV attributes on the relation |

Takeaway for the talk: OTel and OpenInference record what happened and when (a tree of timed spans). AgentSec plus PROV also records why one thing led to another (typed causal links, hashes, justification). For example, our dataset #3 shows the OTel half at scale, while AgentSec shows the provenance half. When converting real traces into the AgentSec shape, `generated`/`used_by` can be derived from the span tree. `caused`, `triggered` and `validated_by` cannot; our audit layer has to add them, and that is part of our contribution.

---

## 4. Top 3 for us

**1. DTap-Bench Agent Trajectories (Apache-2.0).** It matches the story best. Frontier agents (including Gemini 3 Pro preview, close to our Gemini demo brain) run benign and attacked tasks in realistic MCP tools, and each run carries a judge verdict: `task_success` and `attack_success`, by risk category and by direct versus indirect injection. That gives us real risky-action rates, attack success by model and by domain, trace-length distributions (step_count, tool_count, duration) and outliers. It also gives a climax candidate: "the agent finished the task AND leaked the data", where the task-success and attack-success columns are both true. Download one or two model folders (well under 2 GB) instead of the whole repo. Treat it as sandbox data and mask the realistic gmail addresses.

**2. SWE-rebench leaderboard trajectories (CC BY 4.0).** This is the best "audit at scale" EDA set: 27,348 recent runs from 30 models with a clean event schema (tool_call / tool_result with status and exit_code), cost, tokens and wall time. It supports missing-value analysis (null exit codes, truncated tool results), outliers (very long runs, cost spikes), failure rates by model and scaffold, and a fair model comparison (same 110 tasks, 5 runs each). The 2611.17440 paper (NeurIPS 2026 workshop) shows that agents with the same solve rate behave differently, which is a good "behaviour, not just outcome" message for an audit talk. 673 MB in total, and one config can be loaded on its own.

**3. Exgentic traces-v2 (OTel GenAI-native; licence to confirm).** This is the bridge to standards. It is the only large set already in OpenTelemetry GenAI spans (`invoke_agent` > `chat` / `execute_tool`, status codes, `error.type`, timestamps, evaluation events), so we can show the AgentSec-to-OTel mapping on 10,573 real runs and compute failed-span rates by model and harness (the README reports claude_code at 29.28% vs tool_calling at 0.23%). Its weak point is the missing licence on v2. If the authors don't answer, fall back to v1 (`Exgentic/agent-llm-traces`, CDLA-Permissive-2.0, 1,781 sessions, 984 MB) or swap in MCPMark logs (MIT) or MAST-Data (CC BY 4.0) for the failure-taxonomy angle.

---

## 5. Risks / caveats
- **"Real" means real models in fake worlds.** None of these are production logs. DTap, tau-bench, AgentDojo and AppWorld environments are seeded sandboxes. Say this on the data-ethics slide; it also explains why AgentSec being synthetic is a common situation.
- **Label quality.** DTap `attack_success`, AgentDojo `security`, MAST annotations (LLM judge) and SWE-rebench `resolved` (tests) are all automated. Check a small sample by hand and report agreement before calling it ground truth.
- **AgentDojo naming trap.** `security = True` means the attack succeeded, and crashed runs are recorded as `security = True`.
- **Missing licences.** Exgentic v2, AgentSuite tau/tau2, Who&When (HF card), SWE-Gym sampled and AgentInstruct have no licence on the card. Do not redistribute them; cite them and use them for analysis only, or ask the authors.
- **Third-party model terms.** SWE-rebench's LEGAL.md warns that model-provider terms apply to the outputs. Fine for academic analysis, but don't use the data to train a competing model.
- **PII.** SWE trajectories contain real GitHub code (developer names and emails can appear). DTap contains realistic gmail addresses. tau-bench contains realistic fake names and zip codes. Mask them in screenshots.
- **Size and laptop.** Avoid HAL (113 GB), SWE-smith (3.2 GB) and SWE-rebench-openhands (2.1 GB, 16.6 GB in memory). Even 2.2 expands to about 4.8 GB in memory, so read parquet with column selection (skip `trajectory` for the EDA tables) or stream with `datasets` / `pyarrow`.
- **DTap completeness.** The HF listing caps at 100,000 files, so my counts are lower bounds (the openclaw folder is cut off). The task totals in the README (2,806 benign + 3,876 malicious per model) don't divide evenly into the ~7,366 runs per model I counted, so some tasks may have repeats. Check this after download.
- **Heterogeneous schemas.** Every dataset uses a different trace format. Budget time for one converter into the AgentSec-like table (session, step, role, tool_name, args, output, status, error, ts).
- **Standards are moving.** The OTel GenAI conventions are "Development" status and just moved repos (v0.1.0, 2026-11-21). Attribute names can still change, so cite the version.
- **Name clash.** DTap has an `openclaw/` framework folder. It is unrelated to WeClawArena (the other group's subject), but say so if someone asks.
- **Unverified items:** TRAIL's internal format (gated), Who&When's ICML venue, PROV-AGENT class names, and MCP-Atlas trajectory authorship.
