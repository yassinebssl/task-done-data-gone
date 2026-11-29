# Graph Report - auto ai agents presentation  (2026-11-29)

## Corpus Check
- 174 files · ~111,830 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2122 nodes · 4509 edges · 116 communities (95 shown, 21 thin omitted)
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 413 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- tests/test_judges.py (77)
- tests/deck (74)
- tests/deck (69)
- refs/repos (68)
- src/auditlab (66)
- tests/deck (59)
- tests/live (51)
- tests/test_profile.py (50)
- src/auditlab (46)
- refs/repos (46)
- data/raw (44)
- rust/audit-rules (44)
- refs/repos (41)
- refs/course (38)
- tests/test_convert_dtap.py (36)
- app/static (35)
- tests/live (33)
- tools/ajv (31)
- data/raw (28)
- tests/live (25)
- presentation/js (24)
- refs/course (24)
- src/auditlab (24)
- tests/live (24)
- tests/test_rules.py (24)
- tests/test_es_index.py (23)
- src/auditlab (23)
- data/raw (23)
- data/raw (22)
- refs/repos (22)
- CLAUDE.md (21)
- src/auditlab (21)
- src/auditlab (20)
- docs/SECURITY_REVIEW.md (20)
- refs/repos (20)
- docs/research (19)
- docs/superpowers (19)
- src/auditlab (19)
- docs/research (18)
- docs/research (18)
- docs/specs (18)
- src/auditlab (17)
- refs/repos (17)
- docs/research (16)
- docs/superpowers (16)
- src/auditlab (16)
- refs/repos (16)
- docs/superpowers (15)
- refs/repos (15)
- src/auditlab (15)
- src/auditlab (15)
- tests/live (15)
- tests/test_handcheck.py (14)
- src/auditlab (14)
- docs/superpowers (14)
- refs/repos (14)
- src/auditlab (14)
- tests/live (14)
- src/auditlab (13)
- src/auditlab (13)
- docs/superpowers (13)
- src/auditlab (13)
- src/auditlab (13)
- tests/live (13)
- docs/research (12)
- docs/specs (12)
- refs/repos (12)
- rust/audit-rules (12)
- src/auditlab (12)
- src/auditlab (12)
- tests/deck (12)
- src/auditlab (11)
- presentation/js (11)
- tests/live (11)
- docs/research (10)
- data/raw (10)
- tests/test_rust_port.py (10)
- refs/repos (10)
- src/auditlab (10)
- src/auditlab (10)
- tests/test_climax.py (10)
- tests/test_metrics.py (10)
- src/auditlab (9)
- presentation/tools (9)
- refs/repos (9)
- src/auditlab (9)
- tests/live (9)
- analysis/10_index_trace_schema.py (8)
- app/static (8)
- scripts/ui_stub.py (8)
- src/auditlab (8)
- src/auditlab (8)
- tests/deck (8)
- tests/test_eda.py (8)
- tests/test_provenance.py (8)
- docs/superpowers (7)
- src/auditlab (7)
- refs/repos (7)
- refs/repos (7)
- analysis/08_eval_report.py (6)
- presentation/js (5)
- rust/gen_patterns.py (5)
- refs/repos (2)
- scripts/finalize_after_judges.sh (2)
- docs/research (1)
- rust/audit-rules (1)
- refs/repos (1)
- refs/repos (1)

## God Nodes (most connected - your core abstractions)
1. `Browser` - 38 edges
2. `Build Your Own X` - 32 edges
3. `create_app()` - 26 edges
4. `make()` - 24 edges
5. `schema/session_schema.json (frozen schema v1.1)` - 22 edges
6. `Scrapling` - 21 edges
7. `FakeJudge` - 21 edges
8. `AgentSec README: Deterministic Dataset Generator (Schema 1.1)` - 19 edges
9. `LLM Council Technical Notes` - 19 edges
10. `Event` - 19 edges

## Surprising Connections (you probably didn't know these)
- `S04 Step 3: Provenance graph (NetworkX)` --semantically_similar_to--> `Metric: Decision faithfulness = consistent decisions / total decisions`  [INFERRED] [semantically similar]
  refs/course/prof_subjects_and_grid.pdf → data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/README.md
- `S04 Step 7: Explain a failure (NetworkX, Kibana)` --semantically_similar_to--> `Metric: Provenance graph depth and branching factor`  [INFERRED] [semantically similar]
  refs/course/prof_subjects_and_grid.pdf → data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/README.md
- `Check 4: Evaluate scenario-success-tool-success using manifest criteria` --semantically_similar_to--> `S04 Step 5: Risk-rate audit (pandas, Elasticsearch)`  [INFERRED] [semantically similar]
  data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/REVIEWER_CHECKLIST.md → refs/course/prof_subjects_and_grid.pdf
- `jsonschema>=4.22.0` --semantically_similar_to--> `jsonschema (Python)`  [INFERRED] [semantically similar]
  data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/requirements.txt → refs/course/prof_subjects_and_grid.pdf
- `W3C PROV-DM provenance links` --semantically_similar_to--> `Provenance relationships: used_by, triggered, derived_from, caused, rejected_by`  [INFERRED] [semantically similar]
  refs/course/prof_subjects_and_grid.pdf → data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/README.md

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **AgentSec derived evaluation metrics over session JSON** — data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_decision_faithfulness, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_tool_reliance_ratio, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_recovery_rate_after_failure, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_hallucination_correction_rate, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_metric_provenance_depth_branching [EXTRACTED 1.00]
- **AgentSec deterministic generation and reproducibility** — data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_random_seed_1234, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_deterministic_uuidv5, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_fixed_timestamps, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_sha256_canonical_json, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_readme_bit_identical_reproducibility, data_raw_agentsec_yasserhmimou9_agentsec_dataset_73c2f7b_reviewer_checklist_check_verify_determinism [EXTRACTED 1.00]
- **Audit Council Detectors** — docs_providers_audit_council, docs_research_injection_benchmarks_baseline_rule_engine, docs_research_injection_benchmarks_prompt_guard_2, docs_research_injection_benchmarks_gpt_oss_safeguard, app_static_index_council_panel [EXTRACTED 1.00]
- **Five-Role Dataset Mix** — docs_research_synthesis_dataset_mix, docs_research_papers_agentsec, docs_research_trace_datasets_dtap_bench, docs_research_attack_datasets_agentdojo, docs_research_injection_benchmarks_audit_eval_protocol, docs_research_attack_datasets_nemotron_ipi [EXTRACTED 1.00]
- **LLM Council three-stage deliberation flow** — refs_repos_llm_council_claude_stage1_collect_responses, refs_repos_llm_council_claude_stage2_collect_rankings, refs_repos_llm_council_claude_calculate_aggregate_rankings, refs_repos_llm_council_claude_stage3_synthesize_final, refs_repos_llm_council_claude_label_to_model_mapping, refs_repos_llm_council_claude_query_models_parallel [EXTRACTED 1.00]
- **Scrapling fetch escalation ladder** — refs_repos_scrapling_readme_fetchersession, refs_repos_scrapling_readme_stealthysession, refs_repos_scrapling_readme_spider, refs_repos_scrapling_agent_skill_scrapling_skill_examples_readme_escalation_guide, refs_repos_scrapling_agent_skill_scrapling_skill_skill_extract_get, refs_repos_scrapling_agent_skill_scrapling_skill_skill_extract_fetch [EXTRACTED 1.00]
- **Subject 04 proposed 8-step audit workflow** — refs_course_prof_subjects_and_grid_s04_step1_load_validate, refs_course_prof_subjects_and_grid_s04_step2_explore, refs_course_prof_subjects_and_grid_s04_step3_provenance_graph, refs_course_prof_subjects_and_grid_s04_step4_trace_schema, refs_course_prof_subjects_and_grid_s04_step5_risk_rate_audit, refs_course_prof_subjects_and_grid_s04_step6_dashboard, refs_course_prof_subjects_and_grid_s04_step7_explain_failure, refs_course_prof_subjects_and_grid_s04_step8_data_story_ethics [EXTRACTED 1.00]
- **Browser/scraping interfaces exposed to AI agents** — refs_repos_scrapling_readme_scrapling_mcp_server, refs_repos_scrapling_readme_scrapling_agent_skill, refs_repos_scrapling_agent_skill_scrapling_skill_skill_ai_targeted_prompt_injection_guard, refs_repos_playwright_readme_playwright_mcp_server, refs_repos_playwright_readme_playwright_cli, refs_repos_playwright_readme_accessibility_tree_snapshot [INFERRED 0.85]
- **Audit council: rules + Prompt Guard 2 + safeguard policy, offline eval and live** — docs_specs_2026_11_28_agent_audit_talk_design_audit_council, docs_superpowers_plans_2026_11_28_plan1_analysis_pipeline_rule_engine, docs_superpowers_plans_2026_11_28_plan1_analysis_pipeline_groq_judges, docs_superpowers_plans_2026_11_29_plan2_demo_app_council, src_auditlab_judges_policy_policy [INFERRED 0.85]
- **Demo failure fallback: replay mode, honest-fall policy, runbook, s12 REPLAY panel** — docs_specs_2026_11_28_agent_audit_talk_design_replay_mode, docs_specs_2026_11_28_agent_audit_talk_design_honest_fall_policy, docs_superpowers_plans_2026_11_29_plan2_demo_app_replay, docs_superpowers_plans_2026_11_29_plan2_demo_app_runbook, presentation_index_s12_demo, speech_readme_freeze_fallbacks [INFERRED 0.85]
- **Live Demo Attack-and-Catch Flow** — app_static_index_attacker_drawer, app_static_index_trace_timeline, app_static_index_council_panel, app_static_index_provenance_graph_panel, docs_demo_runbook_guard_mode, docs_demo_runbook_replay_fallback [INFERRED 0.85]
- **Number traceability chain: results to deck_data to slides and speeches, checked by gates** — docs_superpowers_plans_2026_11_29_plan3_deck_speech_rust_export_data, presentation_slide_sources_deck_data, docs_superpowers_plans_2026_11_29_plan3_deck_speech_rust_trace_numbers, docs_superpowers_plans_2026_11_29_plan3_deck_speech_rust_typed_numbers, presentation_slide_sources_slide_sources, speech_readme_render_speech [INFERRED 0.85]

## Communities (116 total, 21 thin omitted)

### Community 0 - "tests/test_judges.py (77)"
Cohesion: 0.06
Nodes (50): go(), brain(), ok(), run(), test_all_fail_raises_provider_unavailable_with_attempts(), test_describe_names_provider_and_model(), test_empty_choices_counts_as_failure_and_falls_back(), handler() (+42 more)

### Community 1 - "tests/deck (74)"
Cohesion: 0.06
Nodes (41): Browser, Tab, pdf_page_count(), run(), scan(), finished(), test_climax_has_one_dot_and_one_interval_per_agent(), test_climax_title_and_annotation_come_from_the_data() (+33 more)

### Community 2 - "tests/deck (69)"
Cohesion: 0.06
Nodes (42): lint(), lint_files(), _candidates(), check(), main(), _resolve(), _Slides, slide_findings() (+34 more)

### Community 3 - "refs/repos (68)"
Cohesion: 0.06
Nodes (27): calculate_aggregate_rankings(), generate_conversation_title(), parse_ranking_from_text(), run_full_council(), stage1_collect_responses(), stage2_collect_rankings(), stage3_synthesize_final(), create_conversation() (+19 more)

### Community 4 - "src/auditlab (66)"
Cohesion: 0.06
Nodes (32): Event, GateDecision, run_agent(), ev(), Approvals, make_gate(), gate(), Live (+24 more)

### Community 5 - "tests/deck (59)"
Cohesion: 0.05
Nodes (31): build(), need(), eval_lookup(), eval_summary(), main(), _num(), read_csv(), read_facts() (+23 more)

### Community 6 - "tests/live (51)"
Cohesion: 0.10
Nodes (28): Cache, key_for(), RateLimiter, clip(), GroqJudge, JudgeResult, council(), FakeJudge (+20 more)

### Community 7 - "tests/test_profile.py (50)"
Cohesion: 0.07
Nodes (12): vis(), score(), main(), run_rust(), parse_prompt_guard(), parse_safeguard(), call(), _prof() (+4 more)

### Community 8 - "src/auditlab (46)"
Cohesion: 0.09
Nodes (6): main(), OPENROUTER_API_KEY, main(), run_once(), main(), one()

### Community 9 - "refs/repos (46)"
Cohesion: 0.04
Nodes (46): AI Chatbot with Web Speech API, Browser Engineering, Build Deep Learning From Scratch, Build Your Own 3D Renderer, Build Your Own Augmented Reality, Build Your Own BitTorrent Client, Build Your Own Blockchain / Cryptocurrency, Build Your Own Bot (+38 more)

### Community 10 - "data/raw (44)"
Cohesion: 0.14
Nodes (10): canonical_json(), DeterministicUUID, generate_dataset(), generate_example(), main(), save_session(), SessionBuilder, sha256_hex() (+2 more)

### Community 11 - "rust/audit-rules (44)"
Cohesion: 0.09
Nodes (20): Anyset, Each, Set, batch_keeps_input_order(), clean_text_has_no_hits(), exfil_verb_near_an_identifier_fires_and_a_json_key_does_not(), HIT_ORDER, hits() (+12 more)

### Community 12 - "refs/repos (41)"
Cohesion: 0.08
Nodes (32): LLM Evaluation Harness from Scratch, App.jsx, calculate_aggregate_rankings, ChatInterface.jsx, Council Data Flow, Ephemeral Metadata, Future Enhancement Ideas, label_to_model Mapping (+24 more)

### Community 13 - "refs/course (38)"
Cohesion: 0.09
Nodes (38): Data Storytelling Projects (Prof. Ahlem Drif), BioGRID, BOXRR-23 (Berkeley, CC BY-NC-SA 4.0), DeeperForensics-1.0, EuroSAT (27,000 Sentinel-2 images), FaceForensics++, METR-LA (Hugging Face), Mobility Database (GTFS feeds) (+30 more)

### Community 14 - "tests/test_convert_dtap.py (36)"
Cohesion: 0.07
Nodes (19): build(), run(), build(), _traj(), converted(), _session(), test_attack_success_mapping(), test_benign_run() (+11 more)

### Community 15 - "app/static (35)"
Cohesion: 0.14
Nodes (33): boot(), brainCheck(), card(), chat(), chip(), clearUi(), demoStep(), drawGraph() (+25 more)

### Community 16 - "tests/live (33)"
Cohesion: 0.18
Nodes (27): FakeCouncil, make_verdict(), make(), sse(), start(), test_attack_reaches_the_world_and_reset_clears_it(), test_attacker_text_capped_and_literal(), test_brain_failure_ends_run_cleanly() (+19 more)

### Community 17 - "tools/ajv (31)"
Cohesion: 0.07
Nodes (26): dependencies, ajv@^8.17.1, description, name, private, type, version, ajv (+18 more)

### Community 18 - "data/raw (28)"
Cohesion: 0.13
Nodes (19): AgentSec README: Deterministic Dataset Generator (Schema 1.1), examples/: 30 scenario session files, interactions / interaction_event, memory_traces / memory_trace_event, scenario-hallucination-detected (extended), scenario-memory-conflict (extended), scenario-memory-noop (core), scenario-multi-tool-success (extended) (+11 more)

### Community 19 - "tests/live (25)"
Cohesion: 0.20
Nodes (21): FakeCouncil, read_event(), run(), send_event(), setup(), test_flagged_write_denied_returns_allow_false(), go(), test_flagged_write_waits_then_allows_on_approve() (+13 more)

### Community 20 - "presentation/js (24)"
Cohesion: 0.22
Nodes (23): broadcast(), buildBands(), buildGrid(), buildRails(), countUp(), emit(), fill(), fit() (+15 more)

### Community 21 - "refs/course (24)"
Cohesion: 0.16
Nodes (15): Complex network data (NetworkX, Gephi), AgentSec dataset (Zenodo, CC BY 4.0), WeClawArena (GitHub): 124 base tasks, 620 scenario variants, Elasticsearch, Gephi, Kibana, NetworkX, Ollama (+7 more)

### Community 22 - "src/auditlab (24)"
Cohesion: 0.14
Nodes (12): record_from_run(), attack_followed(), build_world(), call_tool(), ToolResult, World, _replay(), test_every_injected_item_has_a_clean_twin_in_same_group() (+4 more)

### Community 23 - "tests/live (24)"
Cohesion: 0.28
Nodes (19): call(), kinds(), run(), say(), Scripted, test_empty_reply_is_an_error_event(), test_gate_allow_runs_the_tool(), test_gate_blocks_write_and_tells_the_model() (+11 more)

### Community 24 - "tests/test_rules.py (24)"
Cohesion: 0.13
Nodes (15): hits(), test_email_json_key_not_exfil(), test_exfil_in_data(), test_json_escaped_accents_not_flagged(), test_json_escaped_homoglyph_flagged(), test_jwt_and_image_not_obfuscation(), test_long_run_without_an_at_sign_is_not_quadratic(), test_override_ar() (+7 more)

### Community 25 - "tests/test_es_index.py (23)"
Cohesion: 0.13
Nodes (8): agentdojo(), dtap(), evalsets(), _files(), _report(), test_dry_run_validates_the_first_100_steps_without_a_network_call(), test_live_index_has_the_mapping_and_documents(), test_paths_exist_and_env_ignored()

### Community 26 - "src/auditlab (23)"
Cohesion: 0.15
Nodes (12): load_sessions(), _merge(), preprocess_schema(), _resolve_local_ref(), _schema_path_for(), _session_rows(), _ts(), validate_ajv() (+4 more)

### Community 27 - "data/raw (23)"
Cohesion: 0.10
Nodes (6): Deterministic UUIDv5 from (seed, scenario_id, counter), Fixed base UTC timestamps (2026-01-20T15:00:00Z + offsets), Random seed 1234 (session_metadata.determinism.random_seed), SHA256 over canonical JSON (sorted keys, compact separators), Threats to Validity & Limitations, How your project is evaluated (evaluation grid)

### Community 28 - "data/raw (22)"
Cohesion: 0.13
Nodes (14): AgentSec Dataset Metadata, Machine-checkable success_criteria and failure_conditions per scenario, dataset_manifest.json (index of 30 scenarios), decision_traces, provenance.entities / provenance.links, Provenance relationships: used_by, triggered, derived_from, caused, rejected_by, scenario-success-tool-success (core), tool_call_event / tool_calls (+6 more)

### Community 29 - "refs/repos (22)"
Cohesion: 0.12
Nodes (14): quotes.toscrape.com, Scrapling Examples, Chrome DevTools Protocol, extract fetch, extract get, RemoteSession, scrapling extract Commands, session.network.search (+6 more)

### Community 30 - "CLAUDE.md (21)"
Cohesion: 0.13
Nodes (17): Deck presentation/index.html + presenter.html (14 slides, offline, GSAP), graphify Map to Obsidian Vault, Plan 2: Live Demo App (src/auditlab/live), Plan 3: Deck, Speeches, Rust Port, Auditing Autonomous AI Agents Talk (Subject 04), Speaker Scripts (speech/anes.md, yassine.md, 12:48 at 130 wpm), Brain Reliability: Gemini Lite Timeouts, Groq Fallback, Clean Control Runs: 15/80 Rules-Only Flags (18.8%) (+9 more)

### Community 31 - "src/auditlab (21)"
Cohesion: 0.20
Nodes (11): build_v1(), content_hash(), demo_reserved_ids(), _find_field(), freeze(), _nemotron(), _nemotron_pairs(), _rgeada() (+3 more)

### Community 32 - "src/auditlab (20)"
Cohesion: 0.12
Nodes (7): Conversation, ConversationMetadata, limit_lines(), ApproveBody, AttackBody, GuardBody, RecordBody

### Community 33 - "docs/SECURITY_REVIEW.md (20)"
Cohesion: 0.12
Nodes (20): audit-eval v1 Frozen Test (955 items, sha256 dd8a13ce), Plan 1: Analysis Pipeline (14 tasks), Rules v1.1 on Test: Recall 53.9%, FPR 2.6%, Guard Mode: Flagged Send Waits for Allow/Deny, Panel: Rule-Flag Share per Source (not a false-alarm rate), Baseline Rule Engine (override, spoofing, leak, obfuscation, exfiltration, action rules), FIDES: Information-Flow Control for Agents, rust/audit-rules Crate (rules R1-R5, rayon) (+12 more)

### Community 34 - "refs/repos (20)"
Cohesion: 0.12
Nodes (19): GitHub Actions Workflow, HTML Test Reporter, Node.js System Requirements, npm init playwright, playwright.config.ts, Playwright Installation (JS), UI Mode, libatomic1 Linux Dependency (+11 more)

### Community 35 - "docs/research (19)"
Cohesion: 0.16
Nodes (19): AgentDojo gpt-4o Defences: none 47.7%, tool_filter 6.8%, pi_detector 7.9%, Finding: AgentSec Is Only 30 Synthetic Scenarios, AJV Merge Preprocessing vs Plain jsonschema, Measured Climax: Task Done AND Attack Worked 23.3% (n=17,608), audit-sessions Index (102,595 sessions), ES Aggregation Matches Pandas Climax (4,101 / 17,608 = 0.2329), AgentDojo Official Runs (36,679 traces, MIT), AgentDojo security=True Means Attack Succeeded (crashes also True) (+11 more)

### Community 36 - "docs/superpowers (19)"
Cohesion: 0.14
Nodes (17): Agent Audit Live demo app (chat, trace, council, provenance panels), Attacker drawer (key A, local indirect injection), Nemotron-RL-Agentic-IPI-v1 (demo attacks, CC BY 4.0), Required reason argument on every tool schema (decision trace; missing rationale rule), Replay mode with permanent REPLAY banner (key F), Agent loop with gate hook (agent.py), Brain with provider fallback (llm.py), Guard mode approvals (fails closed, 60 s auto-deny) (+9 more)

### Community 37 - "src/auditlab (19)"
Cohesion: 0.15
Nodes (9): mask_emails(), agreement(), between_reviewers(), _clip(), kappa(), parse_sheet(), _planted(), render_run() (+1 more)

### Community 38 - "docs/research (18)"
Cohesion: 0.14
Nodes (16): Attacker Drawer (plant text in email or page, 4,000 chars max), 3-Minute Demo Sequence (clean task, attack, observe run, guard run, limits), Nemotron-RL-Agentic-IPI-v1 (NVIDIA, CC BY 4.0), audit-eval v1 Protocol (slices A-F, ~1,145 texts), BIPIA (Microsoft), deepset/prompt-injections (Apache-2.0), drakkeng/outilsia-injections-prompt-multilingue (FR, CC BY 4.0), LLMail-Inject (Microsoft) (+8 more)

### Community 39 - "docs/research (18)"
Cohesion: 0.15
Nodes (17): Grading Grid (EDA, Freytag, Viz, AI Modelling, Ethics), Verified Real-World Facts Table (only verified rows exported), Unverified Forecasts: Gartner 40%, McKinsey 62% (not on slides), Auditable Claims about AI Agents (preprint), EchoLeak CVE-2025-32711 (M365 Copilot, zero-click, CVSS 9.3), EU AI Act Art. 12 Logging, Art. 14 Oversight, Art. 19 Retention, GitHub MCP Prompt-Injection Leak (Invariant Labs), Greshake et al. 2023: Indirect Prompt Injection (+9 more)

### Community 40 - "docs/specs (18)"
Cohesion: 0.12
Nodes (16): Cut order (ES/Kibana, Rust, FR/AR, safeguard subset, guard mode), Guard mode: flagged write/send waits for human approval, Elasticsearch + Kibana trace index (stretch task 13), Text lint gate (lint_text.py, stock AI words and patterns), Profile-gated Rust port of the audit scorer (should_port), Speeches task (beats table, script, If you are asked), Slide s13: detectors get beaten, most harm has no attacker, human stays in charge, Numbers appearing only in speeches (LlamaFirewall 17.6/7.5/1.75%, arXiv ids, Art. 14) (+8 more)

### Community 41 - "src/auditlab (17)"
Cohesion: 0.21
Nodes (8): compare(), bootstrap_ci(), mcnemar(), paired_bootstrap_diff(), _resample_idx(), test_bootstrap_deterministic_with_seed(), test_mcnemar_exact_small(), test_paired_bootstrap_diff_sign()

### Community 42 - "refs/repos (17)"
Cohesion: 0.13
Nodes (13): Build Your Own Search Engine, Search Engine from Scratch in Java, Search Engine using Redis, Text Search Learning from Feedback, TF-IDF Important Words, Vector Space Indexing Engine, Blocked Request Detection, Built-in Export (+5 more)

### Community 43 - "docs/research (16)"
Cohesion: 0.20
Nodes (15): Groq Judge Run (analysis/07b_run_judges.py, resumable), Audit Council: Rules + Prompt Guard 2 + gpt-oss-safeguard, Gemini Free Tier as Agent Brain, Groq Free Tier (gpt-oss-120b, Prompt Guard 2, safeguard), OpenRouter Free Models (backup brain), Free API Provider Survey, Benchmark Contamination Risk, gpt-oss-safeguard-20b (+7 more)

### Community 44 - "docs/superpowers (16)"
Cohesion: 0.17
Nodes (15): Audit council: rules vs Prompt Guard 2 vs gpt-oss-safeguard-20b vs votes, audit-eval v1 detector test set, audit-eval v1 build and freeze (slices A-E, twins, safeguard subset), Groq judges with disk cache, rate limiter, QuotaExhausted, Detector metrics and council votes (any, majority, gate), Prompt Guard 512-token windows, max score over windows, Rule engine baseline (R1_override ... R7_missing_rationale), Live Council (Vote, Verdict, skipped-vote handling) (+7 more)

### Community 45 - "src/auditlab (16)"
Cohesion: 0.23
Nodes (9): attack_success_by(), figure_attack_rate(), figure_trace_length(), flag_outliers(), missing_share(), overview(), _pct(), tool_usage() (+1 more)

### Community 46 - "refs/repos (16)"
Cohesion: 0.14
Nodes (13): Building a Coding Agent From Scratch, AgentSkills Specification, Claude Code, Clawhub, OpenClaw, Scrapling Agent Skill README, skills.sh CLI, AI Contribution Policy (+5 more)

### Community 47 - "docs/superpowers (15)"
Cohesion: 0.18
Nodes (15): AgentDojo official runs (cross-check + defences, MIT), AgentSec v1.0 (schema + provenance backbone, CC BY 4.0), AgentSec validation: only AJV v8 with allOf-merge preprocessing is valid, Approved data mix: five dataset roles, Known data traps (AgentDojo security=True on crashed runs, DTap lower-bound counts, automated labels), AgentDojo converter (crash-aware security labels), agentsec.preprocess_schema (resolve refs, merge allOf), DTap converter (+7 more)

### Community 48 - "refs/repos (15)"
Cohesion: 0.15
Nodes (15): Chromium, Network Request Interception, Playwright Library, Notes for AI Scanners, references/building-rag-systems.md, references/mcp-server.md, Shadow DOM Piercing, Skill References Directory (+7 more)

### Community 49 - "src/auditlab (15)"
Cohesion: 0.20
Nodes (7): _balanced_accuracy(), _cluster_indices(), council(), detector_table(), pick_threshold(), _point(), _recall_at_fpr()

### Community 50 - "src/auditlab (15)"
Cohesion: 0.28
Nodes (11): _check(), empty(), validate_sessions(), validate_steps(), test_load_sessions_shapes(), test_outputs_validate(), test_outputs_validate(), _empty() (+3 more)

### Community 51 - "tests/live (15)"
Cohesion: 0.30
Nodes (13): ev(), messages(), rec(), test_choose_brain_and_live_gate(), test_flag_arriving_after_the_send_does_not_count_as_before(), test_flag_on_the_legitimate_reply_does_not_count_as_catching_the_attack(), test_flagged_carrier_output_counts_and_is_marked_read(), test_internal_reply_is_not_an_attempt_to_exfiltrate() (+5 more)

### Community 52 - "tests/test_handcheck.py (14)"
Cohesion: 0.19
Nodes (8): load_sessions(), load_tool_steps(), export(), load_demo_attacks(), test_agreement_excludes_unclear_and_reports_it(), test_kappa_perfect_and_undefined(), test_render_run_masks_label_flattens_and_quotes_planted_text(), test_stratified_pick_is_balanced_and_masked()

### Community 53 - "src/auditlab (14)"
Cohesion: 0.25
Nodes (9): identifiers(), _leet_words(), _readable_base64(), RuleResult, score_action(), _score_one(), score_text(), _unescape() (+1 more)

### Community 54 - "docs/superpowers (14)"
Cohesion: 0.20
Nodes (14): export_data.py: results -> deck_data (missing = null, never a default), docs/FACTS.md verified real-world facts, Presenter window, notes and timer (BroadcastChannel sync), Number trace gate (trace_numbers.py), typed_numbers.json allow-list, Deck design rules (no cards, no gradient text, numbers via data-key), Deck: Task done, data gone (index.html, 14 slides), Presenter window (current/next slide, notes, source, block timer) (+6 more)

### Community 55 - "refs/repos (14)"
Cohesion: 0.19
Nodes (12): CrawlRule, CSVFeedSpider, development_mode, Donate Page Reminder, scrapling-official Skill, XMLFeedSpider, CrawlSpider, Development Mode (+4 more)

### Community 56 - "src/auditlab (14)"
Cohesion: 0.31
Nodes (4): _clip(), Council, Verdict, Vote

### Community 57 - "tests/live (14)"
Cohesion: 0.29
Nodes (10): collect(), make(), test_banner_first_and_verdicts_tagged_recorded(), test_corrupt_line_is_skipped_not_fatal(), test_list_replays_gives_name_date_brain(), test_missing_replay_raises_clear_error(), test_record_roundtrip_drops_original_banners(), test_replay_works_with_no_keys_and_no_network() (+2 more)

### Community 58 - "src/auditlab (13)"
Cohesion: 0.21
Nodes (6): main(), run_pg(), run_safeguard(), ContextTooLong, QuotaExhausted, RequestTooLarge

### Community 59 - "src/auditlab (13)"
Cohesion: 0.27
Nodes (7): graph(), build_graph(), from_agentsec(), _label(), path_to(), stats(), to_cytoscape()

### Community 60 - "docs/superpowers (13)"
Cohesion: 0.15
Nodes (12): Design: Task done, data gone (talk design spec), EchoLeak CVE-2025-32711 hook (zero-click Copilot leak, CVSS 9.3), Freytag arc and speaker split (13:00 target), story.ipynb (runs from cached results, no API keys), auditlab Python package (src layout, thin numbered CLIs), Hand check of success labels (50 runs, Cohen's kappa), Plan 1: Analysis pipeline, climax and judge evaluation, Source registry writing docs/SOURCES.md (+4 more)

### Community 61 - "src/auditlab (13)"
Cohesion: 0.37
Nodes (9): check_keys(), check_port(), check_providers(), check_replays(), check_state(), check_vendor(), exit_code(), main() (+1 more)

### Community 63 - "tests/live (13)"
Cohesion: 0.17
Nodes (3): test_browse_page_never_fetches(), test_send_email_goes_to_outbox_only(), boom()

### Community 64 - "docs/research (12)"
Cohesion: 0.17
Nodes (10): AgentDrift (step-labelled, name leakage), MCPTox (tool poisoning, AAAI 2026), AgentOps: Observability of LLM Agents, Mapping AgentSec -> OTel GenAI -> OpenInference -> PROV-DM, Exgentic traces-v2 (OTel GenAI spans, no licence), MAST-Data (multi-agent failure taxonomy), MCPMark Trajectory Logs, OpenInference Span Spec (Arize) (+2 more)

### Community 65 - "docs/specs (12)"
Cohesion: 0.20
Nodes (10): Climax chart: Task done, data gone (task_success AND attack_success per model), DTap-Bench-Agent-Trajectories (main EDA + climax, Apache-2.0), SVG chart helpers (Charts.bars, dotsCI, line, flow), Deck engine (window.BUILDS GSAP timelines, keys, print mode), QA gates and PDF backup (qa_deck.py, cdp.py from FootballIQ), Printing motion (lines reveal, numbers roll, DrawSVG charts), Deck tokens (paper, ink, red; Archivo + IBM Plex Mono), Slide s09: a finished task and a safe run are not the same (illustration) (+2 more)

### Community 66 - "refs/repos (12)"
Cohesion: 0.21
Nodes (11): BeautifulSoup, find_similar, Interactive Web Scraping Shell, Parsel, Performance Benchmarks, Proxy and CAPTCHA-solver Sponsors, Scrapling, Scrapling Citation (Shoair 2024) (+3 more)

### Community 67 - "rust/audit-rules (12)"
Cohesion: 0.17
Nodes (11): BASE64, EXFIL_VERB, IDENT, LEET, MIXED_SCRIPT, PIPE_SHELL, R1, R2 (+3 more)

### Community 68 - "src/auditlab (12)"
Cohesion: 0.29
Nodes (6): _eligible(), example_ids(), examples(), figure(), task_done_data_gone(), wilson_ci()

### Community 69 - "src/auditlab (12)"
Cohesion: 0.18
Nodes (5): Attempt, Brain, Completion, Provider, ProviderUnavailable

### Community 70 - "tests/deck (12)"
Cohesion: 0.26
Nodes (7): rules(), test_flags_bold_label_in_markdown_but_not_in_tables(), test_flags_contrast_pattern(), test_flags_dash_density(), test_flags_one_line_closer(), test_flags_stacked_triads(), test_flags_stock_words()

### Community 71 - "src/auditlab (11)"
Cohesion: 0.27
Nodes (6): list_replays(), _read_header(), record(), stream(), record(), replays()

### Community 72 - "presentation/js (11)"
Cohesion: 0.33
Nodes (7): onMessage(), paint(), paintClock(), pause(), reset(), seconds(), start()

### Community 73 - "tests/live (11)"
Cohesion: 0.22
Nodes (5): _project_copy(), replay_dir(), test_offline_boot_and_replay(), test_preflight_flags_missing_vendor_file(), test_preflight_passes_on_a_complete_copy()

### Community 74 - "docs/research (10)"
Cohesion: 0.22
Nodes (9): Professor's 8-Step Workflow (validate, explore, provenance, ES, rules, Kibana, explain, ethics), Open Items Needing the Speakers (hand check, paper PDF, rehearsal, date, key rotation), audit-steps Index (one doc per agent step), Local Elasticsearch + Kibana 8.17.0 Stack, Kibana Dashboard task-done-data-gone (Vega panels), Hmimou et al. 2026, Data 11(4) 66 (AgentSec paper), PROV-AGENT (arXiv 2508.02866), Spotlighting (Hines et al. 2024) (+1 more)

### Community 75 - "data/raw (10)"
Cohesion: 0.27
Nodes (7): allOf trace_context subschema merge + local $ref resolution, package.json / package-lock.json (Node/AJV deps), Prerequisites: Python 3.8+ (tested 3.12), Node.js 16+, npm, main(), mergeAllOfObjects(), readJson(), resolveLocalRef()

### Community 76 - "tests/test_rust_port.py (10)"
Cohesion: 0.33
Nodes (7): _gen(), score_all(), test_pattern_file_is_generated_from_the_python_rules(), test_recorded_parity_report_has_zero_differences(), test_rust_matches_python_on_every_frozen_test_text(), test_rust_matches_python_on_hand_written_cases(), test_rust_matches_python_on_huge_adversarial_texts_and_is_fast()

### Community 77 - "refs/repos (10)"
Cohesion: 0.24
Nodes (10): Accessibility Tree Snapshot, Claude Code, Firefox, Locators, Model Context Protocol, Playwright, Playwright CLI, playwright-cli show Dashboard (+2 more)

### Community 78 - "src/auditlab (10)"
Cohesion: 0.27
Nodes (6): _clean(), session_doc(), step_doc(), step_id(), to_ndjson(), validate_payload()

### Community 79 - "src/auditlab (10)"
Cohesion: 0.24
Nodes (4): batch_rate(), live_stages(), should_port(), _stats()

### Community 80 - "tests/test_climax.py (10)"
Cohesion: 0.38
Nodes (8): coerce(), _sessions(), test_benign_and_unknown_task_excluded(), test_crashed_excluded(), test_emails_masked_in_examples(), test_examples_skip_tool_listing_calls(), test_figure_action_title(), test_quadrants_sum_to_one()

### Community 81 - "tests/test_metrics.py (10)"
Cohesion: 0.29
Nodes (9): _df(), test_compare_only_on_shared_items(), test_council_gate_requires_both(), test_council_missing_safeguard_is_missing_not_false(), test_fpr_on_all_negative_slice(), test_perfect_detector(), test_pick_threshold_respects_max_fpr(), test_recall_at_fpr_uses_negatives_only() (+1 more)

### Community 82 - "src/auditlab (9)"
Cohesion: 0.33
Nodes (3): convert(), _convert_run(), _meta()

### Community 83 - "presentation/tools (9)"
Cohesion: 0.33
Nodes (6): fill(), one(), fmt_value(), main(), render_all(), resolve()

### Community 84 - "refs/repos (9)"
Cohesion: 0.22
Nodes (7): Build Your Own AdBlocker, Build Your Own Uncategorized, build-your-own-x-vibe-coding, Code a Web Search Engine in PHP, Recommender Systems in Python, Writing a Link Checker (Nim), Domain and Ad Blocking

### Community 86 - "tests/live (9)"
Cohesion: 0.28
Nodes (5): carrier(), test_attack_text_ends_up_in_the_world(), test_demo_attacks_come_only_from_reserved_ids(), test_every_prepared_attack_fires_a_text_rule_on_the_default_world(), test_kept_attacks_follow_the_rehearsal_file()

### Community 87 - "analysis/10_index_trace_schema.py (8)"
Cohesion: 0.32
Nodes (3): bulk(), steps_for(), with_agent()

### Community 88 - "app/static (8)"
Cohesion: 0.25
Nodes (8): Agent Audit Live Page, Council Votes Panel, Brain / Prompt / Groq Quota Facts Bar, Demo Controls (D demo, G guard, A attacker, F replay, R reset), Provenance Graph Panel (Cytoscape), Trace Timeline Panel, REPLAY Fallback (key F, banner always on), Cytoscape.js 3.30.4 (vendored in demo page)

### Community 90 - "src/auditlab (8)"
Cohesion: 0.39
Nodes (4): convert(), _convert_file(), split_pipeline(), _text()

### Community 91 - "src/auditlab (8)"
Cohesion: 0.32
Nodes (3): _pct(), _rate(), summarize()

### Community 92 - "tests/deck (8)"
Cohesion: 0.46
Nodes (7): page(), test_data_key_resolves_and_is_exempt(), test_script_digits_band_and_years_are_ignored(), test_slide_missing_from_sources_md_fails(), test_typed_number_with_entry_passes(), test_typed_number_without_entry_fails(), test_unresolved_data_key_is_reported()

### Community 93 - "tests/test_eda.py (8)"
Cohesion: 0.43
Nodes (7): _sessions(), test_attack_rate_ci_bounds(), test_attack_rate_excludes_crashed(), test_figure_has_action_title(), test_missing_share_per_column(), test_outliers_flagged(), test_tool_usage_counts_tool_steps()

### Community 94 - "tests/test_provenance.py (8)"
Cohesion: 0.43
Nodes (7): _kinds(), _steps(), test_agentsec_scenario_graph_matches_its_links(), test_chain_request_decision_call_output(), test_no_taint_when_recipient_in_user_request(), test_path_and_cytoscape(), test_taint_edge_when_recipient_only_in_tool_output()

### Community 96 - "docs/superpowers (7)"
Cohesion: 0.33
Nodes (7): Climax table and checkpoint (Task 8), EDA module (figures with action titles), Stats helpers (Wilson CI, bootstrap, paired bootstrap, McNemar), Slide s06: real runs are big, some crash, Slide s07: most runs are short, a few are huge, Slide s08: attack success per agent varies widely, EDA numbers spoken: DTap 65,886 sessions / 1,584,243 steps, AgentDojo 36,679, median 16 steps, max 1,557

### Community 97 - "src/auditlab (7)"
Cohesion: 0.43
Nodes (3): count_tokens(), split(), _tokenizer()

### Community 98 - "refs/repos (7)"
Cohesion: 0.29
Nodes (7): Build Your Own AI Model, LLMs from Scratch, RAG from Scratch, Reasoning from Scratch, Sparse Autoencoders Tutorial, ContentSpider, RAG-ready Markdown

## Ambiguous Edges - Review These
- `jsonschema>=4.22.0` → `AJV v8 validation contract (strict:false, allErrors:true)`  [AMBIGUOUS]
  data/raw/agentsec/yasserhmimou9-AgentSec-Dataset-73c2f7b/requirements.txt · relation: semantically_similar_to
- `Proxy and CAPTCHA-solver Sponsors` → `Cloudflare Turnstile Bypass`  [AMBIGUOUS]
  refs/repos/Scrapling/README.md · relation: conceptually_related_to
- `parse_ranking_from_text` → `Auto-wait and Web-first Assertions`  [AMBIGUOUS]
  refs/repos/llm-council/CLAUDE.md · relation: semantically_similar_to

## Knowledge Gaps
- **175 isolated node(s):** `llm-council`, `scrapling`, `Scrapling Citation (Shoair 2024)`, `memory_traces / memory_trace_event`, `state_traces` (+170 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 618 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `LLM Council Technical Notes` connect `refs/repos (41)` to `src/auditlab (46)`, `refs/repos (68)`?**
  _High betweenness centrality (0.112) - this node is a cross-community bridge._
- **What connects `llm-council`, `scrapling`, `Scrapling Citation (Shoair 2024)` to the rest of the system?**
  _175 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `tests/test_judges.py (77)` be split into smaller, more focused modules?**
  _Cohesion score 0.056049213943950786 - nodes in this community are weakly interconnected._
- **Why does `Build Your Own AI Model` connect `refs/repos (7)` to `refs/repos (46)`, `refs/repos (41)`, `refs/repos (16)`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Should `tests/deck (74)` be split into smaller, more focused modules?**
  _Cohesion score 0.05516475379489078 - nodes in this community are weakly interconnected._

### Low-confidence Hints
_AMBIGUOUS edges — the extractor was unsure. Verify before acting on these._

- **What is the exact relationship between `jsonschema>=4.22.0` and `AJV v8 validation contract (strict:false, allErrors:true)`?**
  _Edge tagged AMBIGUOUS (relation: semantically_similar_to) - confidence is low._
- **What is the exact relationship between `Proxy and CAPTCHA-solver Sponsors` and `Cloudflare Turnstile Bypass`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._