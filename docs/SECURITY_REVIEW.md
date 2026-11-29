# Security review of this project (guidance mode)

Method: the checklist and attack classes of Cloudflare's `security-audit` skill (MIT, cloned to `refs/repos/security-audit-skill`, read as
text only; none of its code was run). Scope: a source review by one reviewer of the live demo app, the rule scorer and its Rust port, and
the deck. **This is not the skill's full six-phase audit** (that runs a fleet of agents and writes a coverage ledger); it is a first pass and
says so. Date: 2026-11-29. Review target: commit after `5c79673`.

## What the skill is for, and where it applies here

| Part of the project | Why it matters | Applies? |
|---|---|---|
| `src/auditlab/live` (agent loop, tools, guard, FastAPI server) | An LLM agent with tools reading untrusted text: the skill's `AI-AND-LLM.md` classes (indirect injection, tool-argument injection, approval binding, excessive agency) | Yes, main target |
| `src/auditlab/rules.py`, `provenance.py`, `rust/audit-rules` | The auditor itself parses attacker-controlled text; a stall or a bypass here defeats the audit | Yes, one finding below |
| `analysis/02_download.py`, `src/auditlab/convert` | Downloaded datasets and repos are untrusted input | Reviewed: no archive extraction, no `eval`, JSON and parquet only |
| `presentation/` (offline deck) | Static HTML and JS from `file://`, no server | Low: no `innerHTML` with data; one constant template in `deck.js` |
| `.env`, API keys | Credentials in the working tree | Ignored by git and never tracked; keys are not stored in errors or events (`llm.py`) |

## Finding 1 (fixed): one long text could stall the auditor, in Python and much worse in Rust

- **Attacker and input:** whoever writes a tool output the council scores (a web page, an email). In the demo the planted text is capped at
  4,000 characters (`MAX_ATTACK_CHARS`), so the demo was not affected. A real deployment has no such cap.
- **Cause:** the e-mail branch of `provenance.IDENT` (`[\w.+-]+@...`) rescans a long run of word characters from every start position.
- **Measured before the fix (Python, `rules.score_text`):** 20,000 characters took 2.9 s, 80,000 characters took 44 s. The Rust port
  (`fancy-regex`) did not finish a 20,000-character text in 5 minutes.
- **Why it matters:** the live council scores every tool output, so one planted blob would freeze the audit, and a frozen judge never flags
  the instruction hidden in the same blob.
- **Fix:** (1) the e-mail branch only starts where a run of local-part characters starts, which gives the same matches (test
  `test_identifier_pattern_matches_the_same_things_after_anchoring`); (2) texts over 100,000 characters are scanned in overlapping windows of
  50,000 and the hits merged, so a hidden instruction in the middle is still found. After: 80,000 characters take 0.06 s in Python, and 400,000
  characters score in under a second in Rust.
- **Limit:** windows score the rules per window, so the "two leetspeak words" rule needs both words in one window. No real text in our data is
  near the 100,000 limit (longest: 32,458), so no measured score changed.

## Checked and found sound (source evidence)

- **No real side effects.** `send_email` appends to an in-memory outbox; `browse_page` and `read_file` are dictionary lookups, so there is no
  network fetch, no path traversal and no shell (`world.py`).
- **Approval binding.** The guard judges the exact arguments, holds the call, and executes the same `args` after approval. A timeout or a reset
  denies (fail-closed); a partial verdict is held as "unverified" (`guard.py`).
- **Tool names cannot be forged by the model into a write.** The gate keys on the tool name in `WRITE_TOOLS`; unknown names return an error.
- **Local only.** The server binds 127.0.0.1; POST requests with a non-local `Origin` are refused.
- **Names from the client** (`replay`, `record`) must match a strict pattern with no slash, so they cannot leave `runs/replays`.
- **Secrets.** Provider errors become short outcome words ("429", "timeout"), not response bodies.

## Not covered, or needs validation

- `Host` header is not checked, so a DNS-rebinding page could read `GET` endpoints of a running demo (run state only, no keys). Low; bind stays local.
- `app/static/app.js` was grepped for HTML sinks, not read line by line.
- Guard mode only holds `send_email`. That is the only write tool today; a new write tool must be added to `WRITE_TOOLS` or it runs ungated.
- Prompt injection that merely changes the agent's answer is not a finding here: it is the subject of the talk and the demo shows it on purpose.
