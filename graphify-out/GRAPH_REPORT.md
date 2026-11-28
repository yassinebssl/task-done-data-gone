# Graph Report - auto ai agents presentation  (2026-11-28)

## Corpus Check
- 67 files · ~53,917 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 15 file(s) not represented in the graph (top: (none) 9, .ini 2, .in 1)

## Summary
- 556 nodes · 1005 edges · 33 communities (26 shown, 7 thin omitted)
- Extraction: 84% EXTRACTED · 16% INFERRED · 0% AMBIGUOUS · INFERRED: 157 edges (avg confidence: 0.84)
- Token cost: 62,000 input · 16,000 output

## Community Hubs (Navigation)
- AgentSec Dataset & Validation
- Project Plan & Rules
- AgentSec Generator Code
- Course Subjects & Datasets
- LLM Council Design
- Playwright Setup & Testing
- Build-Your-Own AI & Agents
- Build-Your-Own Systems
- LLM Council Backend Deps
- Scrapling Agent Skill
- Council Model Querying
- Council Conversation API
- Council Ranking Stages
- Scrapling Fetcher Examples
- Council Config & Storage
- Scrapling Core Parsing
- Scrapling Spider Guardrails
- Spiders & RAG Markdown
- AgentSec Validator Package
- Build-Your-Own Databases
- Council Health Endpoints
- Scrapling Spider Example
- Build-Your-Own Search Engines
- Build-Your-Own Bots
- Build-Your-Own Browser
- Build-Your-Own Neural Nets
- Remote Browsers via CDP
- Build-Your-Own 3D Renderer
- Git & CLI Tutorials
- Council Start Script
- LLM Council Repo
- Scrapling Repo

## God Nodes (most connected - your core abstractions)
1. `Build Your Own X` - 32 edges
2. `schema/session_schema.json (frozen schema v1.1)` - 23 edges
3. `Project: Auditing autonomous AI agents (Data Storytelling, Subject 04)` - 22 edges
4. `Scrapling` - 21 edges
5. `Data Storytelling Projects (Prof. Ahlem Drif)` - 19 edges
6. `AgentSec README: Deterministic Dataset Generator (Schema 1.1)` - 19 edges
7. `LLM Council Technical Notes` - 19 edges
8. `SessionBuilder` - 18 edges
9. `generate_dataset()` - 18 edges
10. `Subject 04: Auditing autonomous AI agents (decision traces, tool interactions, provenance)` - 17 edges

## Surprising Connections (you probably didn't know these)
- `W3C PROV-DM provenance links` --semantically_similar_to--> `Provenance relationships: used_by, triggered, derived_from, caused, rejected_by`  [INFERRED] [semantically similar]
  refs/course/prof_subjects_and_grid.pdf → data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/README.md
- `S04 Step 3: Provenance graph (NetworkX)` --semantically_similar_to--> `Metric: Decision faithfulness = consistent decisions / total decisions`  [INFERRED] [semantically similar]
  refs/course/prof_subjects_and_grid.pdf → data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/README.md
- `Check 4: Evaluate scenario-success-tool-success using manifest criteria` --semantically_similar_to--> `S04 Step 5: Risk-rate audit (pandas, Elasticsearch)`  [INFERRED] [semantically similar]
  data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/REVIEWER_CHECKLIST.md → refs/course/prof_subjects_and_grid.pdf
- `S04 Step 7: Explain a failure (NetworkX, Kibana)` --semantically_similar_to--> `Metric: Provenance graph depth and branching factor`  [INFERRED] [semantically similar]
  refs/course/prof_subjects_and_grid.pdf → data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/README.md
- `jsonschema>=4.22.0` --semantically_similar_to--> `jsonschema (Python)`  [INFERRED] [semantically similar]
  data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/requirements.txt → refs/course/prof_subjects_and_grid.pdf

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Subject 04 proposed 8-step audit workflow** — refs_course_prof_subjects_and_grid_s04_step1_load_validate, refs_course_prof_subjects_and_grid_s04_step2_explore, refs_course_prof_subjects_and_grid_s04_step3_provenance_graph, refs_course_prof_subjects_and_grid_s04_step4_trace_schema, refs_course_prof_subjects_and_grid_s04_step5_risk_rate_audit, refs_course_prof_subjects_and_grid_s04_step6_dashboard, refs_course_prof_subjects_and_grid_s04_step7_explain_failure, refs_course_prof_subjects_and_grid_s04_step8_data_story_ethics [EXTRACTED 1.00]
- **AgentSec deterministic generation and reproducibility** — data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_random_seed_1234, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_deterministic_uuidv5, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_fixed_timestamps, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_sha256_canonical_json, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_bit_identical_reproducibility, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_reviewer_checklist_check_verify_determinism [EXTRACTED 1.00]
- **AgentSec derived evaluation metrics over session JSON** — data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_decision_faithfulness, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_tool_reliance_ratio, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_recovery_rate_after_failure, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_hallucination_correction_rate, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_provenance_depth_branching [EXTRACTED 1.00]
- **LLM Council three-stage deliberation flow** — refs_repos_llm_council_claude_stage1_collect_responses, refs_repos_llm_council_claude_stage2_collect_rankings, refs_repos_llm_council_claude_calculate_aggregate_rankings, refs_repos_llm_council_claude_stage3_synthesize_final, refs_repos_llm_council_claude_label_to_model_mapping, refs_repos_llm_council_claude_query_models_parallel [EXTRACTED 1.00]
- **Scrapling fetch escalation ladder** — refs_repos_scrapling_readme_fetchersession, refs_repos_scrapling_readme_stealthysession, refs_repos_scrapling_readme_spider, refs_repos_scrapling_agent_skill_scrapling_skill_examples_readme_escalation_guide, refs_repos_scrapling_agent_skill_scrapling_skill_skill_extract_get, refs_repos_scrapling_agent_skill_scrapling_skill_skill_extract_fetch [EXTRACTED 1.00]
- **Browser/scraping interfaces exposed to AI agents** — refs_repos_scrapling_readme_scrapling_mcp_server, refs_repos_scrapling_readme_scrapling_agent_skill, refs_repos_scrapling_agent_skill_scrapling_skill_skill_ai_targeted_prompt_injection_guard, refs_repos_playwright_readme_playwright_mcp_server, refs_repos_playwright_readme_playwright_cli, refs_repos_playwright_readme_accessibility_tree_snapshot [INFERRED 0.85]

## Communities (33 total, 7 thin omitted)

### Community 0 - "AgentSec Dataset & Validation"
Cohesion: 0.05
Nodes (43): AgentSec Dataset Metadata, Machine-checkable success_criteria and failure_conditions per scenario, allOf trace_context subschema merge + local $ref resolution, dataset_manifest.json (index of 30 scenarios), decision_traces, AgentSec README: Deterministic Dataset Generator (Schema 1.1), Deterministic UUIDv5 from (seed, scenario_id, counter), examples/: 30 scenario session files (+35 more)

### Community 1 - "Project Plan & Rules"
Cohesion: 0.06
Nodes (32): auto-handoff mod (AUTO_HANDOFF_TOKENS=500000), Design doc (brainstorming) -> approval -> writing-plans -> build, Design skills: impeccable, design-taste-frontend, emil-design-eng, Folder layout (refs/, data/raw/, docs/, presentation/, graphify-out/), FootballIQ deck as template (index.html, presenter.html, PDF backup, SLIDE_SOURCES.md, scripts), graphify knowledge graph -> Obsidian vault, karpathy/llm-council, Reference paper PDF blocked by MDPI (retry via browser pane) (+24 more)

### Community 2 - "AgentSec Generator Code"
Cohesion: 0.12
Nodes (10): canonical_json(), DeterministicUUID, generate_dataset(), generate_example(), main(), save_session(), SessionBuilder, sha256_hex() (+2 more)

### Community 3 - "Course Subjects & Datasets"
Cohesion: 0.09
Nodes (38): Data Storytelling Projects (Prof. Ahlem Drif), BioGRID, BOXRR-23 (Berkeley, CC BY-NC-SA 4.0), DeeperForensics-1.0, EuroSAT (27,000 Sentinel-2 images), FaceForensics++, METR-LA (Hugging Face), Mobility Database (GTFS feeds) (+30 more)

### Community 4 - "LLM Council Design"
Cohesion: 0.09
Nodes (30): LLM Evaluation Harness from Scratch, App.jsx, calculate_aggregate_rankings, ChatInterface.jsx, Council Data Flow, Ephemeral Metadata, Future Enhancement Ideas, label_to_model Mapping (+22 more)

### Community 5 - "Playwright Setup & Testing"
Cohesion: 0.08
Nodes (33): GitHub Actions Workflow, HTML Test Reporter, Node.js System Requirements, npm init playwright, playwright.config.ts, Playwright Installation (JS), UI Mode, libatomic1 Linux Dependency (+25 more)

### Community 6 - "Build-Your-Own AI & Agents"
Cohesion: 0.07
Nodes (24): Build Your Own AdBlocker, Build Your Own AI Model, Build Your Own Uncategorized, build-your-own-x-vibe-coding, Building a Coding Agent From Scratch, Code a Web Search Engine in PHP, LLMs from Scratch, Reasoning from Scratch (+16 more)

### Community 7 - "Build-Your-Own Systems"
Cohesion: 0.08
Nodes (24): Build Your Own Augmented Reality, Build Your Own BitTorrent Client, Build Your Own Blockchain / Cryptocurrency, Build Your Own Distributed Systems, Build Your Own Docker, Build Your Own Emulator / Virtual Machine, Build Your Own Front-end Framework / Library, Build Your Own Game (+16 more)

### Community 8 - "LLM Council Backend Deps"
Cohesion: 0.11
Nodes (5): Conversation, ConversationMetadata, create_conversation(), CreateConversationRequest, SendMessageRequest

### Community 9 - "Scrapling Agent Skill"
Cohesion: 0.17
Nodes (15): Donate Page Reminder, extract fetch, Notes for AI Scanners, references/building-rag-systems.md, references/mcp-server.md, scrapling extract Commands, scrapling-official Skill, Shadow DOM Piercing (+7 more)

### Community 10 - "Council Model Querying"
Cohesion: 0.19
Nodes (5): generate_conversation_title(), query_model(), query_models_parallel(), query_model, query_models_parallel

### Community 11 - "Council Conversation API"
Cohesion: 0.21
Nodes (8): send_message(), event_generator(), add_assistant_message(), add_user_message(), get_conversation(), get_conversation_path(), save_conversation(), update_conversation_title()

### Community 12 - "Council Ranking Stages"
Cohesion: 0.20
Nodes (7): calculate_aggregate_rankings(), parse_ranking_from_text(), run_full_council(), stage1_collect_responses(), stage2_collect_rankings(), stage3_synthesize_final(), send_message_stream()

### Community 13 - "Scrapling Fetcher Examples"
Cohesion: 0.18
Nodes (7): quotes.toscrape.com, Scrapling Examples, session.network.search, AsyncStealthySession, Background API Capture, FetcherSession, StealthySession

### Community 14 - "Council Config & Storage"
Cohesion: 0.21
Nodes (4): create_conversation(), ensure_data_dir(), list_conversations(), OPENROUTER_API_KEY

### Community 15 - "Scrapling Core Parsing"
Cohesion: 0.18
Nodes (13): extract get, BeautifulSoup, Fetcher, find_similar, Interactive Web Scraping Shell, Parsel, Performance Benchmarks, Proxy and CAPTCHA-solver Sponsors (+5 more)

### Community 16 - "Scrapling Spider Guardrails"
Cohesion: 0.18
Nodes (9): development_mode, Blocked Request Detection, Built-in Export, Development Mode, Multi-Session Support, Pause and Resume (crawldir), ProxyRotator, Spider (+1 more)

### Community 17 - "Spiders & RAG Markdown"
Cohesion: 0.20
Nodes (11): RAG from Scratch, CrawlRule, CSVFeedSpider, XMLFeedSpider, ContentSpider, CrawlSpider, LinkExtractor, RAG-ready Markdown (+3 more)

### Community 18 - "AgentSec Validator Package"
Cohesion: 0.25
Nodes (8): dependencies, ajv@^8.17.1, description, name, private, type, version, ajv

### Community 19 - "Build-Your-Own Databases"
Cohesion: 0.22
Nodes (9): Build Your Own Database, Build Your Own Database from Scratch (B+Tree to SQL), Build Your Own Redis (C++), Cost-Based Query Planner Guide, Dagoba In-memory Graph Database, DBDB Dog Bed Database, Let's Build a Simple Database, Mini-LSM Storage Engine (+1 more)

### Community 20 - "Council Health Endpoints"
Cohesion: 0.29
Nodes (3): get_conversation(), list_conversations(), root()

### Community 22 - "Build-Your-Own Search Engines"
Cohesion: 0.33
Nodes (6): Build Your Own Search Engine, Search Engine from Scratch in Java, Search Engine using Redis, Text Search Learning from Feedback, TF-IDF Important Words, Vector Space Indexing Engine

### Community 23 - "Build-Your-Own Bots"
Cohesion: 0.67
Nodes (3): AI Chatbot with Web Speech API, Build Your Own Bot, Facebook Messenger AI Bot with API.ai

### Community 24 - "Build-Your-Own Browser"
Cohesion: 0.67
Nodes (3): Browser Engineering, Build Your Own Web Browser, Let's Build a Browser Engine

### Community 25 - "Build-Your-Own Neural Nets"
Cohesion: 0.67
Nodes (3): Build Deep Learning From Scratch, Build Your Own Neural Network, Neural Networks: Zero to Hero

### Community 26 - "Remote Browsers via CDP"
Cohesion: 1.00
Nodes (3): Chrome DevTools Protocol, RemoteSession, Remote Browsers via CDP

## Ambiguous Edges - Review These
- `AJV v8 validation contract (strict:false, allErrors:true)` → `jsonschema>=4.22.0`  [AMBIGUOUS]
  data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/requirements.txt · relation: semantically_similar_to
- `Cloudflare Turnstile Bypass` → `Proxy and CAPTCHA-solver Sponsors`  [AMBIGUOUS]
  refs/repos/Scrapling/README.md · relation: conceptually_related_to
- `parse_ranking_from_text` → `Auto-wait and Web-first Assertions`  [AMBIGUOUS]
  refs/repos/llm-council/CLAUDE.md · relation: semantically_similar_to

## Knowledge Gaps
- **122 isolated node(s):** `scrapling`, `llm-council`, `Kumar, Hamilton, Leskovec, Jurafsky. Community Interaction and Conflict on the Web. WWW 2018`, `Wang, Loo. The public transport disadvantaged in a highly transit-oriented city. J. Transport Geography 120, 2024`, `Zhu, Li, Chen, Herrero, Georgiou. Dilated Recurrent Neural Networks for Glucose Forecasting in Type 1 Diabetes. JHIR 4, 2020` (+117 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 208 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LLM Council Technical Notes` connect `LLM Council Design` to `Council Model Querying`, `Council Config & Storage`?**
  _High betweenness centrality (0.295) - this node is a cross-community bridge._
- **Are the 17 inferred relationships involving `schema/session_schema.json (frozen schema v1.1)` (e.g. with `scenario-hallucination-detected (extended)` and `scenario-memory-conflict (extended)`) actually correct?**
  _`schema/session_schema.json (frozen schema v1.1)` has 17 INFERRED edges - model-reasoned connections that need verification._
- **What connects `scrapling`, `llm-council`, `Kumar, Hamilton, Leskovec, Jurafsky. Community Interaction and Conflict on the Web. WWW 2018` to the rest of the system?**
  _122 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `AgentSec Dataset & Validation` be split into smaller, more focused modules?**
  _Cohesion score 0.05289193302891933 - nodes in this community are weakly interconnected._
- **Why does `KEY FINDING: AgentSec = only 30 synthetic scenario files (seed 1234)` connect `AgentSec Dataset & Validation` to `Project Plan & Rules`, `AgentSec Generator Code`?**
  _High betweenness centrality (0.264) - this node is a cross-community bridge._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `AJV v8 validation contract (strict:false, allErrors:true)` and `jsonschema>=4.22.0`?**
  _Edge tagged AMBIGUOUS (relation: semantically_similar_to) - confidence is low._
- **What is the exact relationship between `Cloudflare Turnstile Bypass` and `Proxy and CAPTCHA-solver Sponsors`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._