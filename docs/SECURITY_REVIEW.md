# Security review (guidance mode)

Method: Cloudflare `security-audit-skill` (MIT, cloned to refs/repos/security-audit-skill, read as text, none of its code
run), files SKILL.md (guidance mode, "require a boundary and result") and AI-AND-LLM.md (tool and action classes).
Not the full six-phase audit. A finding needs a lower-trust principal, a crossed boundary and an observed result.
Prompt injection that only changes the agent's answer is the topic of the talk, not a finding.

## Targets
1. Live demo: agent loop (src/auditlab/live/agent.py), tool dispatcher (world.py), guard approval binding (guard.py),
   server origin checks and replay names (server.py, replay.py), page rendering (app/static/app.js).
2. Rule scorer and every regex on attacker-controlled text (rules.py, provenance.py IDENT, council.py ADDR).
3. Loaders of untrusted JSON and parquet (convert.py, provenance.py, agentsec.py, evalset.py).

## Findings
| # | Attacker → boundary → result | Status | Proof |
|---|---|---|---|
| 1 | A web page the speaker opens, using DNS rebinding to 127.0.0.1 → our server → could read run state over GET (POST was already checked) | fixed: Host header checked on every request | tests/test_live.py::test_foreign_host_refused_on_get |
| 2 | A crafted trace file (DTap metadata string) → `ast.literal_eval` on a huge nested literal → long stall of the converter | fixed: strings over 1 MB are not parsed; Memory/RecursionError caught | tests/test_provenance.py::test_metadata_parser_caps_huge_input |

## Checked and found sound (source evidence)
- Approval binding (AI-AND-LLM "action-confirmation"): approval is keyed by run id + call id and only accepted while that
  call waits (guard.py `answer`); the executed arguments are the same dict that was shown, captured before the wait
  (agent.py). The model has no tool that approves. Timeout returns `timeout_blocked` (fail closed): test_guard_on_fails_closed_on_timeout.
- Tool-argument injection: send_email only appends to an in-memory outbox with length caps; read_email is an exact id match;
  no shell, file, SQL or network sink exists in the fake world (world.py).
- Excessive agency: the agent has 4 tools, one state-changing; no credential is passed to tools.
- Replay names: `^[a-z0-9_-]{1,40}$` and membership in the listed files, so no path traversal (test_replay_names_cannot_escape).
- Untrusted text in the page: every model or tool string is HTML-escaped (`esc` in app.js) before insertion.
- Regex availability: all rule patterns use bounded gaps and no nested quantifiers; texts above 20,000 chars are scanned in
  overlapping windows. 400,000-char adversarial inputs finish in under 2 s each (test_linear_time_on_adversarial_inputs,
  test_ident_regex_linear). Classifier input capped at 200,000 chars and 8 windows.
- Secrets: API keys read from the git-ignored .env, sent only in headers, never logged; error messages carry status codes only.
- Server binds to 127.0.0.1 only; docs, OpenAPI and redoc routes are off.

## Not covered
- Third-party code (onnxruntime, tokenizers, FastAPI, plotly.js) beyond normal use; the Gemini and Groq services themselves.
- Bypass of the rules by an adaptive attacker: this is a detection-quality limit, measured in results/eval, not a code bug.
- Any multi-user deployment: the demo is single-user on a laptop by design.
