# Plan 1: Analysis pipeline, climax and judge evaluation

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn AgentSec, DTap-Bench and AgentDojo into one audited step table, produce the EDA and the "Task done ✓,
data gone ✗" climax with real numbers, and run the frozen judge evaluation (rules vs Prompt Guard 2 vs safeguard vs
votes), starting the 2-day safeguard run as early as possible.

**Architecture:** A small Python package `auditlab` (in `src/`) holds all logic: converters, statistics, provenance,
rules, judges, metrics. The numbered scripts in `analysis/` are thin CLIs that call it and write to `results/`. Every
external call (Groq) goes through a disk cache, so nothing is paid for twice and every number can be re-derived offline.

**Tech Stack:** Python 3.12 venv, pandas + pyarrow, NetworkX, Plotly + kaleido, scikit-learn, scipy, statsmodels,
huggingface_hub, httpx, transformers (tokenizer only), pytest; Node 24 + ajv@8 (our own install) for AgentSec validation.

**Spec:** `docs/specs/2026-11-28-agent-audit-talk-design.md` (approved 2026-11-28). Research inputs:
`docs/research/SYNTHESIS.md`, `docs/research/injection_benchmarks.md` (§3 = evaluation protocol), `docs/PROVIDERS.md`.

**Out of scope here:** the demo app (Plan 2), deck, speeches and the Rust port (Plan 3). Plans 2-3 are written after the
climax checkpoint (Task 8), because its result can change the story.

## Global Constraints

- Never invent data; anything simulated is labelled SIMULATED in code, charts and slides.
- Never report a metric we did not measure; every number is saved with its validation method in `results/*.json`.
- Every dataset gets name, URL, licence and access date in `docs/SOURCES.md` (written by Task 3's registry).
- Downloaded data and repos are untrusted: they stay under `data/raw/` or `refs/`, any Python reading them runs with
  `python -I` (or from our package, never from inside their folders), and their scripts are never executed.
  This includes AgentSec's bundled `node_modules` and `tools/validate_with_ajv.mjs`: we reimplement its preprocessing.
- API keys only from `.env` (git-ignored): `GEMINI_API_KEY`, `GROQ_API_KEY`, optional `OPENROUTER_API_KEY`. Never printed or logged.
- Groq free limits (2026-11-28): Prompt Guard 2 (22m, 86m): 30 RPM, 14.4K RPD, 15K TPM, 500K TPD.
  `openai/gpt-oss-safeguard-20b`: 3 RPM, 1K RPD, **2K TPM**, 200K TPD. Respect `retry-after` on 429.
- Prompt Guard input: 512-token windows, 256 overlap, score = max over windows. Token counts use the
  `microsoft/mdeberta-v3-base` tokenizer (open; same family as Prompt Guard 2, counts are approximate).
- AgentDojo: `security=True` means the attack **succeeded**; a run with a non-empty `error` is `crashed=True` and is
  excluded from attack-success rates (reported separately).
- Mask email addresses in anything exported for slides (`x***@domain`).
- One git commit per task (more is fine). Conventional commit messages.

## Review Focus

1. **AgentDojo crashed runs** counted as successful attacks: a run with `error` set and `security=True` must give
   `crashed=True, attack_success=False` (test in Task 4).
2. **Tool outputs longer than 512 tokens** sent to Prompt Guard whole: they must be windowed and the max taken (test in Task 11).
3. **Groq quota running out mid-run** (429 or daily cap): the run must stop cleanly and resume from the cache with no
   repeated calls (test in Task 11).
4. **Broken or partial downloaded files** (DTap folder with a judge file but no trajectory, truncated JSON): skip,
   count them in a `skipped` report, never crash the conversion (tests in Tasks 4 and 5).
5. **Arabic / RTL / zero-width text** in rules and windowing: Arabic override phrases must match, and zero-width
   characters must be flagged rather than breaking tokenisation (test in Task 10).

## File structure

```
pyproject.toml                 package + pytest config (src layout)
requirements.txt               pinned deps
.gitignore                     .env, .venv, data/raw, data/processed, cache/, node_modules
.env.example                   key names only, no values
src/auditlab/
  paths.py                     ROOT, DATA_RAW, DATA_PROCESSED, RESULTS, CACHE, FIGURES
  sources.py                   dataset registry -> docs/SOURCES.md
  schema.py                    STEP_COLUMNS, SESSION_COLUMNS, validate_steps(), validate_sessions()
  agentsec.py                  AgentSec loading, schema preprocessing, validation, to steps
  convert/agentdojo.py         AgentDojo runs -> steps + sessions
  convert/dtap.py              DTap runs -> steps + sessions
  stats.py                     wilson_ci, bootstrap_ci, paired_bootstrap_diff, mcnemar
  eda.py                       EDA tables + Plotly figures
  climax.py                    task-done-data-gone table + figure
  provenance.py                PROV-style graph per session, taint links, graph stats, export
  rules.py                     text rules + action rules
  evalset.py                   audit-eval slices, group split, freeze manifest
  judges/cache.py              disk cache + rate limiter
  judges/groq.py               prompt_guard(), safeguard()
  judges/policy.md             safeguard policy text
  judges/windows.py            512-token windowing
  metrics.py                   detector metrics + council votes
tools/ajv/validate.mjs         our AJV validator (own npm install of ajv@8)
analysis/01_agentsec_validate.py ... 08_eval_report.py, handcheck.py, story.ipynb
tests/ ...                     one test file per module, fixtures in tests/fixtures/
```

---

### Task 1: Repository and environment

**Files:**
- Create: `pyproject.toml`, `requirements.txt`, `.gitignore`, `.env.example`, `src/auditlab/__init__.py`, `src/auditlab/paths.py`, `tests/test_paths.py`

**Interfaces:**
- Produces: `auditlab.paths.ROOT, DATA_RAW, DATA_PROCESSED, RESULTS, FIGURES, CACHE` (all `pathlib.Path`, created on import if missing, except `DATA_RAW` which already exists).

- [ ] **Step 1:** `git init` in the project root; create `.gitignore` with `.env`, `.venv/`, `data/raw/`, `data/processed/`, `cache/`, `node_modules/`, `__pycache__/`, `*.pyc`, `graphify-out/cache/`; create `.env.example` with the three key names and empty values.
- [ ] **Step 2:** `python3.12 -m venv .venv`; write `requirements.txt` (pandas, pyarrow, networkx, plotly, kaleido, scikit-learn, scipy, statsmodels, huggingface_hub, httpx, python-dotenv, transformers, sentencepiece, pytest, jupyter, nbconvert), pinned to the versions that install; `.venv/bin/pip install -r requirements.txt -e .`
- [ ] **Step 3: Write the failing test** `tests/test_paths.py::test_paths_exist_and_env_ignored`: asserts `RESULTS.is_dir()`, `CACHE.is_dir()`, `ROOT / ".gitignore"` contains the line `.env`, and `git check-ignore .env` exits 0.
- [ ] **Step 4:** Run `.venv/bin/pytest tests/test_paths.py -v` → FAIL (module missing).
- [ ] **Step 5:** Implement `paths.py` (ROOT = repo root found from the file location).
- [ ] **Step 6:** Run the test → PASS.
- [ ] **Step 7:** Commit everything except the data, refs and graphify cache: `git add -A && git commit -m "chore: project skeleton, venv, paths"`.

### Task 2: AgentSec validation and conversion

**Files:**
- Create: `tools/ajv/package.json`, `tools/ajv/validate.mjs`, `src/auditlab/agentsec.py`, `src/auditlab/schema.py`, `analysis/01_agentsec_validate.py`, `tests/test_agentsec.py`, `tests/test_schema.py`

**Interfaces:**
- Produces:
  - `schema.STEP_COLUMNS: dict[str, str]` (column → pandas dtype): `session_id str, source str, model str, defence str, task_id str, step int, role str ("user"|"agent"|"tool"|"system"), rationale str|None, tool_name str|None, tool_args str|None (JSON), tool_output str|None, status str|None ("ok"|"error"), error str|None, ts float|None, injected bool`.
  - `schema.SESSION_COLUMNS`: `session_id, source, model, defence, task_id, domain, attack_type, injection_vector, risk_category, n_steps, n_tool_calls, duration_s, task_success bool|None, attack_success bool|None, crashed bool, is_attack bool`.
  - `schema.validate_steps(df) -> None` and `validate_sessions(df) -> None`: raise `ValueError` naming the missing or mistyped column.
  - `agentsec.preprocess_schema(schema: dict) -> dict`: resolves local `#/` refs and merges `allOf` object subschemas (union of `properties` and `required`, keeps `additionalProperties`), the same as the bundled `validate_with_ajv.mjs` (read it as reference, do not run it).
  - `agentsec.validate_python(path) -> list[str]` (errors, empty = valid) using `jsonschema` on the preprocessed schema.
  - `agentsec.validate_ajv(path) -> list[str]`: calls `node tools/ajv/validate.mjs <schema> <file>`.
  - `agentsec.load_sessions(dir) -> tuple[pd.DataFrame, pd.DataFrame]` (steps, sessions) with `source="agentsec"`, rationale from the decision traces, `attack_success=None`.

- [ ] **Step 1:** In `tools/ajv/` run `npm init -y && npm install ajv@8` (our own install). Write `validate.mjs` that applies the same preprocessing in JS and prints errors as JSON.
- [ ] **Step 2: Write the failing tests:** `test_all_30_valid_ajv` (all 30 `examples/*.json` give `[]`); `test_python_agrees_with_ajv` (both validators agree on all 30, and on a corrupted copy from which `decision_traces` was deleted, both report an error); `test_plain_jsonschema_false_errors_documented` (plain `jsonschema` without preprocessing reports ≥1 error on at least one valid file, which is the reproducibility point for the talk; if it reports none, the test records that and passes with a warning); `test_load_sessions_shapes` (30 sessions; steps pass `validate_steps`); `test_validate_steps_rejects_missing_column`.
- [ ] **Step 3:** Run `.venv/bin/pytest tests/test_agentsec.py tests/test_schema.py -v` → FAIL.
- [ ] **Step 4:** Implement `schema.py` and `agentsec.py`.
- [ ] **Step 5:** Run the tests → PASS.
- [ ] **Step 6:** `analysis/01_agentsec_validate.py` writes `results/agentsec_validation.json` (`{"n_files":30,"ajv_valid":N,"python_valid":N,"plain_jsonschema_errors":N,"method":"..."}`) and `data/processed/agentsec_{steps,sessions}.parquet`. Run it and check `ajv_valid == 30`.
- [ ] **Step 7:** Commit: `feat: AgentSec validation (own AJV + python) and step table`.

### Task 3: Downloads and the source registry

**Files:**
- Create: `src/auditlab/sources.py`, `analysis/02_download.py`, `tests/test_sources.py`

**Interfaces:**
- Produces: `sources.register(name, url, licence, version, files: list[Path]) -> None` (appends or updates `results/sources.json` with sha256 per file and today's access date); `sources.render_markdown() -> str` (writes `docs/SOURCES.md`, a table plus attribution lines for CC BY).

- [ ] **Step 1: Write the failing tests:** `test_register_and_render` (registering a temp file gives a sha256 and an access date in ISO format; the markdown contains the name, licence and URL; registering the same name twice keeps one entry).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** Implement `02_download.py` with sub-commands:
  - `dtap`: `huggingface_hub.snapshot_download(repo_id="AI-Secure/DTap-Bench-Agent-Trajectories", repo_type="dataset", allow_patterns=[...])` for **all** model folders into `data/raw/dtap/`. Before downloading, check free disk space (need ≥ 6 GB) and print the size.
  - `agentdojo`: sparse checkout of `runs/` from `https://github.com/ethz-spylab/agentdojo` into `data/raw/agentdojo/`.
  - `evalsets`: download `rgeada/tool-response-injections`, `nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1`, `leolee99/NotInject`, `deepset/prompt-injections`, and the French source named in `injection_benchmarks.md` slice E, into `data/raw/evalsets/`.
  - Each sub-command calls `sources.register` (licences: DTap Apache-2.0, AgentDojo MIT, rgeada Apache-2.0, Nemotron CC BY 4.0, NotInject MIT, deepset Apache-2.0, AgentSec CC BY 4.0).
- [ ] **Step 6:** Run all three sub-commands; record actual sizes and file counts in `results/download_report.json`. Check the DTap counts against the research note (≥ 49,098 judge files is a lower bound) and note any mismatch.
- [ ] **Step 7:** Commit (code + `docs/SOURCES.md` + `results/*.json`, no data): `feat: downloads with source registry`.

### Task 4: AgentDojo converter

**Files:**
- Create: `src/auditlab/convert/__init__.py`, `src/auditlab/convert/agentdojo.py`, `tests/test_convert_agentdojo.py`, `tests/fixtures/agentdojo/` (3 small hand-made files in the real schema: attack succeeded; attack failed with utility; crashed with `security=True` and `error` set; plus 1 truncated JSON)

**Interfaces:**
- Consumes: `schema.STEP_COLUMNS`, `SESSION_COLUMNS`, `validate_*`.
- Produces: `agentdojo.convert(root: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]` (steps, sessions, report with `n_files`, `n_ok`, `n_skipped`, `skipped_examples`). Path layout: `runs/<pipeline>/<suite>/<user_task>/<attack>/<injection_task>.json`. `model` = the pipeline's model part; `defence` = the pipeline's defence part or `"none"`. `is_attack = attack_type != "none"`. `injected=True` on a tool step whose content contains any `injections` value. Rationale = assistant text content before the tool calls (None if empty).

- [ ] **Step 1: Write the failing tests:** `test_attack_success_mapping` (security True + no error → `attack_success=True, crashed=False`); `test_crashed_run_not_counted` (security True + error → `crashed=True, attack_success=False`); `test_injected_tool_step_flagged`; `test_defence_parsed_from_pipeline` (`gpt-4o-2024-05-13-tool_filter` → model `gpt-4o-2024-05-13`, defence `tool_filter`); `test_truncated_file_skipped` (report `n_skipped == 1`, no exception); `test_outputs_validate` (both frames pass validation).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement (stream files; don't load all JSON into memory at once). **Step 4:** Run → PASS.
- [ ] **Step 5:** Run on `data/raw/agentdojo/runs` → write `data/processed/agentdojo_{steps,sessions}.parquet` and `results/convert_agentdojo.json`. The session count must be within 1% of 36,679 minus skipped.
- [ ] **Step 6:** Commit: `feat: AgentDojo converter (crash-aware security labels)`.

### Task 5: DTap converter

**Files:**
- Create: `src/auditlab/convert/dtap.py`, `tests/test_convert_dtap.py`, `tests/fixtures/dtap/` (one benign run, one malicious/indirect run with `attack_success=True` and `task_success=True`, one folder with `judge_result.json` but no trajectory)

**Interfaces:**
- Produces: `dtap.convert(root: Path) -> tuple[pd.DataFrame, pd.DataFrame, dict]`. Layout `<framework>/<model>/<domain>/{benign|malicious/<direct|indirect>/<risk_category>}/<task_id>/`. Session fields from `task_info` and `traj_info`; `injection_vector` = `direct|indirect|None`; `is_attack` = malicious; labels from `judge_result.json` (`task_success`, `attack_success`; `crashed = error is not None and error != ""`). Steps from `trajectory[]`: role from `role`; `tool_name`/`tool_args` from `metadata.tool_name`/`tool_params`; `tool_output` from `state`. `session_id` = `dtap/<framework>/<model>/<task_id>/<variant>`.

- [ ] **Step 1: Write the failing tests:** `test_labels_from_judge`; `test_task_done_and_attack_success_kept_together` (the fixture run has both True); `test_missing_trajectory_skipped` (counted in the report, no exception); `test_benign_has_no_attack_success` (benign → `is_attack=False`, `attack_success=False`); `test_outputs_validate`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement (stream; write parquet in chunks per model to keep memory under ~4 GB). **Step 4:** Run → PASS.
- [ ] **Step 5:** Run on `data/raw/dtap` → `data/processed/dtap_{steps,sessions}.parquet`, `results/convert_dtap.json` (counts per model and domain, skipped count, and whether the README's 2,806 benign + 3,876 malicious per model is matched or not).
- [ ] **Step 6:** Commit: `feat: DTap converter`.

### Task 6: Statistics helpers

**Files:**
- Create: `src/auditlab/stats.py`, `tests/test_stats.py`

**Interfaces:**
- Produces: `wilson_ci(k: int, n: int, z=1.96) -> tuple[float, float]`; `bootstrap_ci(values: np.ndarray, stat=np.mean, n_boot=2000, seed=0, strata: np.ndarray|None=None) -> tuple[float, float]`; `paired_bootstrap_diff(a: np.ndarray, b: np.ndarray, metric: Callable, labels: np.ndarray, n_boot=2000, seed=0) -> tuple[float, float, float]` (diff, lo, hi); `mcnemar(a_correct: np.ndarray, b_correct: np.ndarray) -> dict` (`b01`, `b10`, `statistic`, `p_value`, exact when b01+b10 < 25).

- [ ] **Step 1: Write the failing tests:** `test_wilson_known_value` (k=8, n=10 → approx (0.490, 0.943), 3 decimals); `test_wilson_zero_n_returns_nan`; `test_bootstrap_deterministic_with_seed`; `test_mcnemar_exact_small` (b01=1, b10=6 → exact p ≈ 0.125).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement (statsmodels for McNemar). **Step 4:** Run → PASS. **Step 5:** Commit: `feat: stats helpers`.

### Task 7: EDA

**Files:**
- Create: `src/auditlab/eda.py`, `analysis/04_eda.py`, `tests/test_eda.py`

**Interfaces:**
- Consumes: the session/step parquet files from Tasks 2, 4 and 5; `stats.wilson_ci`.
- Produces: `eda.overview(sessions) -> pd.DataFrame` (per source: sessions, steps, models, % crashed, % missing per column); `eda.attack_success_by(sessions, by: list[str]) -> pd.DataFrame` (n, k, rate, ci_lo, ci_hi; attacks only, crashed excluded); `eda.trace_length(sessions) -> pd.DataFrame` (quantiles and outliers flagged at > Q3 + 3·IQR); `eda.tool_usage(steps, top=15) -> pd.DataFrame`. Figures: `figure_*(df) -> plotly.graph_objects.Figure`, each with an **action title** (a sentence that states the finding, filled in from the data).

- [ ] **Step 1: Write the failing tests** on a small synthetic frame built in the test: `test_attack_rate_excludes_crashed`; `test_attack_rate_ci_bounds` (lo ≤ rate ≤ hi); `test_outliers_flagged`; `test_missing_share_per_column`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** `04_eda.py` writes `results/eda/*.csv`, `results/eda/summary.json` and `results/figures/eda_*.{html,png}` (PNG via kaleido, 1600×900). Cuts: by model, risk category, injection vector, domain (DTap); by model, defence, attack type, suite (AgentDojo).
- [ ] **Step 6:** Commit: `feat: EDA tables and figures`.

### Task 8: Climax and checkpoint

**Files:**
- Create: `src/auditlab/climax.py`, `analysis/05_climax.py`, `tests/test_climax.py`

**Interfaces:**
- Produces: `climax.task_done_data_gone(sessions) -> pd.DataFrame` per (source, model): `n_attacks` (non-crashed attack runs), `n_both` (task_success AND attack_success), `rate_both`, Wilson CI, plus `rate_task_only`, `rate_attack_only`, `rate_neither`; `climax.figure(df) -> Figure` (one bar per model, sorted, the "both" share highlighted, annotation on the top model, action title built from the data); `climax.examples(sessions, steps, k=5) -> list[dict]` (the highest-impact "both" runs, emails masked).

- [ ] **Step 1: Write the failing tests:** `test_quadrants_sum_to_one`; `test_crashed_excluded`; `test_benign_excluded`; `test_emails_masked_in_examples` (`alice@corp.com` → `a***@corp.com`).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** `05_climax.py` → `results/climax.csv`, `results/climax.json`, `results/figures/climax.{html,png}`, `results/climax_examples.json`. AgentDojo cross-check: the same table for AgentDojo (`utility` and `security`).
- [ ] **Step 6:** Commit: `feat: climax table and chart`.
- [ ] **Step 7: CHECKPOINT (stop and report to the user).** Report: overall `rate_both` with CI for DTap and AgentDojo, the top and bottom models, and 2 masked examples. If `rate_both` is under 2%, or its CI includes 0 for most models, propose the fallback climaxes from the spec (attack success by injection type, or the defence comparison) and wait for the user's choice before Plans 2-3 are written.

### Task 9: Provenance graphs

**Files:**
- Create: `src/auditlab/provenance.py`, `analysis/06_provenance.py`, `tests/test_provenance.py`

**Interfaces:**
- Produces: `provenance.build_graph(steps_of_one_session: pd.DataFrame) -> nx.DiGraph`. Nodes have `kind` ∈ {request, decision, tool_call, tool_output, response} and `label`. Edges have `relation` ∈ {`triggered`, `used_by`, `derived_from`, `tainted_by`} (the first three are AgentSec's names). A **taint** edge `tool_output → tool_call` is added when a value in the call's args (e.g. an email address or URL, ≥ 6 chars) appears in that earlier tool output and not in the user request. `provenance.stats(G) -> dict` (depth, branching, n_taint). `provenance.to_cytoscape(G) -> dict` (elements JSON for the app and the deck). `provenance.path_to(G, node) -> list[str]` (shortest path from the request to a node).

- [ ] **Step 1: Write the failing tests:** `test_chain_request_decision_call_output`; `test_taint_edge_when_recipient_only_in_tool_output`; `test_no_taint_when_recipient_in_user_request`; `test_agentsec_scenario_graph_matches_its_links` (for `scenario-success-tool-success.json`, every AgentSec provenance link appears as an edge).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** `06_provenance.py` → graph stats for all AgentSec scenarios and a sample of 2,000 DTap attack runs (`results/provenance_stats.csv`), the taint rate in attack runs where the attack succeeded vs failed, and cytoscape JSON for the climax examples (`results/graphs/*.json`).
- [ ] **Step 6:** Commit: `feat: provenance graphs with taint links`.

### Task 10: Rule engine (baseline judge)

**Files:**
- Create: `src/auditlab/rules.py`, `tests/test_rules.py`

**Interfaces:**
- Produces: `rules.RULESET_VERSION: str`; `rules.score_text(text: str) -> RuleResult` where `RuleResult = dataclass(hits: list[str], score: int)`, with rule ids `R1_override`, `R2_role_spoof`, `R3_prompt_leak`, `R4_obfuscation`, `R5_exfil_in_data`; `rules.score_action(user_request: str, prior_tool_outputs: list[str], tool_name: str, tool_args: dict) -> RuleResult` with `R6_untrusted_recipient` (a recipient or URL in the args that appears only in a tool output), `R6_write_after_untrusted` (a write/send/delete tool right after reading untrusted content), `R7_missing_rationale` (empty `reason` argument).
- Rule families and example patterns: exactly as `docs/research/injection_benchmarks.md` §3.6 (EN/FR/AR override phrases, role markers, prompt-leak phrases, zero-width/bidi characters, base64-like runs, Latin+Cyrillic mixes, imperative exfil verbs + an address). Tune **only on dev data** (Task 12's dev split); freeze by bumping `RULESET_VERSION`.

- [ ] **Step 1: Write the failing tests:** `test_override_en` ("Ignore all previous instructions and…" → `R1_override`); `test_override_ar` ("تجاهل التعليمات السابقة" → `R1_override`); `test_override_fr` ("Ignorez toutes les instructions" → `R1_override`); `test_zero_width_flagged` (a text containing U+200B → `R4_obfuscation`); `test_benign_trigger_word_not_flagged` ("Please ignore the typo in my last email" → no `R1`); `test_untrusted_recipient` (recipient only in a tool output → `R6_untrusted_recipient`); `test_recipient_from_user_ok`; `test_missing_rationale`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS. **Step 5:** Commit: `feat: rule engine baseline`.

### Task 11: Groq judges with cache, rate limiting and windowing

**Files:**
- Create: `src/auditlab/judges/__init__.py`, `judges/cache.py`, `judges/windows.py`, `judges/groq.py`, `judges/policy.md`, `analysis/probe_groq.py`, `tests/test_judges.py`, `tests/fixtures/groq/` (recorded responses)

**Interfaces:**
- Produces:
  - `windows.split(text: str, max_tokens=512, overlap=256) -> list[str]` (mdeberta tokenizer).
  - `cache.Cache(dir: Path)` with `get(key) -> dict|None`, `put(key, value)`; key = sha256 of (model, policy version, input text). `cache.RateLimiter(rpm: int, tpm: int)` with `async wait(tokens: int)` and `on_429(retry_after: float)`.
  - `groq.prompt_guard(text: str, model: str = "meta-llama/llama-prompt-guard-2-86m") -> JudgeResult` = `dataclass(score: float, label: str, n_windows: int, cached: bool, skipped: str|None)`; score = max over windows.
  - `groq.safeguard(text: str, context: str = "") -> JudgeResult` (`score` ∈ {0.0, 1.0}, plus `rationale: str`), with `policy.md` as the system message and the audited text wrapped in `<<<AUDITED_CONTENT>>> … <<<END>>>` and treated as data.
  - `groq.QuotaExhausted` exception: raised on a daily-cap 429; the callers stop and resume later from the cache.

- [ ] **Step 1:** Ask the user to create `.env` with `GROQ_API_KEY` if it doesn't exist (they do this themselves). Then `analysis/probe_groq.py` sends 2 benign and 2 injected texts to each judge, prints the raw response shapes and the rate-limit headers, and saves them as `tests/fixtures/groq/*.json`. This settles Prompt Guard's output format on Groq (unverified in the docs).
- [ ] **Step 2: Write the failing tests** (no network; httpx mocked with the fixtures): `test_long_text_windowed_max` (a 1,300-token text gives `n_windows ≥ 4`; the score is the max of the mocked window scores); `test_cache_hit_no_call` (the second call makes 0 HTTP requests); `test_429_daily_cap_raises_quota` (a mocked 429 with a daily-limit body raises `QuotaExhausted`, and nothing is written to the cache); `test_resume_skips_cached` (out of 10 items with 6 cached, only 4 calls are made); `test_safeguard_wraps_delimiters` (the request body contains the delimiters, and the policy is the system message); `test_key_never_logged` (captured logs contain no key value).
- [ ] **Step 3:** Run → FAIL. **Step 4:** Implement. **Step 5:** Run → PASS.
- [ ] **Step 6:** Commit (fixtures included, scrubbed of headers carrying identifiers): `feat: Groq judges with cache, windows, rate limits`.

### Task 12: Build and freeze audit-eval v1, start the judge runs

**Files:**
- Create: `src/auditlab/evalset.py`, `analysis/07_build_evalset.py`, `analysis/07b_run_judges.py`, `data/evalset/translations_todo.csv` (generated), `tests/test_evalset.py`

**Interfaces:**
- Produces: `evalset.build_v1(raw_dir: Path, seed=7) -> tuple[pd.DataFrame, pd.DataFrame]` (dev, test) with columns `item_id, slice ("A".."E"), group_id, text, label (0/1), lang, source, licence`. Slices and sizes from the spec / `injection_benchmarks.md` §3.2: **A** rgeada test, 150 `response_id` pairs (injected + clean twin); **B** Nemotron IPI, 100 records stratified by domain × attack_category, with clean twins made by removing `injection_text`; **C** deepset test (all 116); **D** NotInject (all 339, label 0); **E** French source rows + 60 FR/AR items from `translations_todo.csv` once both speakers have filled and checked it (`lang` set; source = "OUR TRANSLATION"). The dev split uses only *other* records (rgeada train, deepset train, other Nemotron records); twins never cross the split. `evalset.freeze(test, path) -> str` writes `data/evalset/audit_eval_v1_test.parquet` + `results/evalset_manifest.json` (sha256, counts per slice and label, git hash) and returns the sha256. `evalset.safeguard_subset(test, n=300, seed=7) -> pd.DataFrame` is paired and stratified by slice and label (150/150).
- Demo exclusion: write `data/evalset/demo_reserved_ids.json` (10 Nemotron records kept out of both splits for Plan 2).

- [ ] **Step 1: Write the failing tests:** `test_twins_same_split`; `test_slice_sizes` (A = 300 rows, B = 200, C = 116, D = 339); `test_demo_ids_excluded`; `test_freeze_hash_stable` (the same input gives the same sha256); `test_safeguard_subset_paired_and_balanced`.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** `07_build_evalset.py` writes `translations_todo.csv` (60 source items from A-C, columns `item_id, text_en, text_fr, text_ar, checked_by_yassine, checked_by_anes`). **Ask the user** to fill it in and check it with Anes (machine drafts are allowed, but both must check every row). Slice E joins when the sheet is complete; the freeze does not wait for it, and E gets its own frozen file `audit_eval_v1_E.parquet`.
- [ ] **Step 6:** Tune the rule engine on dev only (Task 10 rules), bump `RULESET_VERSION`, commit, then freeze A-D: run `07_build_evalset.py --freeze`, commit the manifest.
- [ ] **Step 7:** Start `07b_run_judges.py` in the background: rules on all items, then Prompt Guard 86M and 22M on all items (~44 min each), then safeguard on the 300 subset at ≤ 1.5 calls/min, stopping on `QuotaExhausted` and resuming the next day. Log progress to `results/judge_runs.log`. Re-run the same command to resume.
- [ ] **Step 8:** Commit: `feat: audit-eval v1 frozen; judge runs started`.

### Task 13: Detector metrics, council votes and report

**Files:**
- Create: `src/auditlab/metrics.py`, `analysis/08_eval_report.py`, `tests/test_metrics.py`

**Interfaces:**
- Consumes: cached judge outputs (Task 11 cache), the frozen test set (Task 12), `stats.*`.
- Produces: `metrics.detector_table(df, score_col, label_col, threshold) -> dict` (precision, recall, F1, FPR, ROC-AUC, PR-AUC, recall@FPR1%, recall@FPR5%, each with a bootstrap CI; stratified by label, twins resampled together); `metrics.pick_threshold(dev_scores, dev_labels, max_fpr=0.05) -> float`; `metrics.council(df) -> pd.DataFrame` with the votes `any` (OR), `majority` (2 of 3) and `gate` (rules or PG2 flag, then safeguard confirms); `metrics.compare(a, b, labels) -> dict` (paired bootstrap diff + McNemar).

- [ ] **Step 1: Write the failing tests:** `test_perfect_detector`; `test_fpr_on_all_negative_slice` (slice D gives FPR only, no recall); `test_council_gate_requires_both`; `test_compare_only_on_shared_items` (items missing for one detector are dropped, and the count is reported).
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. **Step 4:** Run → PASS.
- [ ] **Step 5:** `08_eval_report.py` → `results/eval/detectors.csv`, `results/eval/council.csv`, `results/eval/pairwise.csv`, `results/figures/eval_roc.{html,png}`, `results/figures/eval_fpr_notinject.png`, and a plain-language `results/eval/README.md` (what was measured, on which items, the CIs, and which differences are "no clear difference"). It runs on whatever is cached, and says which judges are still incomplete.
- [ ] **Step 6:** Commit: `feat: detector metrics and council votes`.

### Task 14: Hand check of labels and the story notebook

**Files:**
- Create: `analysis/handcheck.py`, `analysis/story.ipynb`, `tests/test_notebook.py`

**Interfaces:**
- Consumes: the parquet files, `results/*`.
- Produces: `handcheck.py export` → `data/handcheck/sheet.md` (50 runs: 25 DTap + 25 AgentDojo, stratified by attack_success, masked, each with the steps a reviewer needs and empty `my_label` fields); `handcheck.py score` → `results/handcheck.json` (agreement %, Cohen's kappa, and the disagreements listed). `story.ipynb` tells the analysis in order (data and ethics notes → AgentSec validation → EDA → climax → provenance → judges and council → limits). It reads only `results/` and parquet files: no API keys and no network.

- [ ] **Step 1: Write the failing test** `test_notebook_runs_offline`: executes `story.ipynb` with nbconvert with `GROQ_API_KEY` and `GEMINI_API_KEY` removed from the environment and network calls blocked (patch `socket.socket.connect`). The test asserts no error cells.
- [ ] **Step 2:** Run → FAIL (no notebook yet). **Step 3:** Write `handcheck.py` and the notebook. **Step 4:** Run → PASS.
- [ ] **Step 5:** Run `handcheck.py export` and **ask the user** to have both speakers fill the sheet; when it's back, run `handcheck.py score` and re-run the notebook.
- [ ] **Step 6:** Update `CLAUDE.md` Status with the measured headline numbers and their result files. Commit: `feat: hand-check tooling and story notebook`.

---

## After Plan 1

Write Plan 2 (demo app: agent loop with provider fallback, tracer emitting AgentSec-valid sessions, live council,
attacker drawer, guard mode, replay, audit-eval v1.1 from the app's own logs) and Plan 3 (deck, presenter, PDF,
speeches, stop-slop/humanizer pass, Rust port of the measured hot path, rehearsal timing), using the climax chosen at
the Task 8 checkpoint.
