# Rust port of the rule scorer (batch path only)

Measured on 2026-11-29, Intel Core i5-8365U (4 cores, 8 threads), the judge run was working in the background, so absolute
speeds are lower than on an idle machine. Files: `results/profile_audit.json`, `results/rust_parity.json`.

## What the profile says

| Stage (live agent step, `results/rehearsal.json`, 25 runs) | Mean per call |
|---|---|
| Rules (`rules.score_text`, in process) | 0.45 ms |
| Prompt Guard 2 (network call to Groq) | 32.5 ms (calls that left the machine took about 300 ms; cached ones about 1 ms) |
| Safeguard judge | not called in the rehearsal |

On the live path the rules are about 1% of the audit time. **A Rust port would not make the demo faster**, so the live path stays
in Python. The speed of the demo is set by API round trips.

The batch path is different. Scoring every AgentDojo tool output (195,229 non-empty texts) with the Python rules runs at about
1,000 texts per second on this machine, so one pass takes about 3 minutes. That is the workload where the rules are the only cost,
and it passed the gate in `src/auditlab/profile.py` (a batch of 120 s or more).

## What was ported

`rust/audit-rules`: the five rule families R1 to R5 of ruleset 1.1.0, `score_texts(&[String]) -> Vec<RuleScore>`, a JSONL command
line (`audit-rules`, `audit-rules --bench N`) and rayon for all cores. The pattern text is **generated** from `rules.py`
(`rust/gen_patterns.py`), and a test fails when the file is stale, so the two engines cannot drift apart silently.

The rust-anything skill describes the method (record, diff, bench, gate). We did not install or run its CLI: it is downloaded
code and the project rule is to run downloaded code only after a look at it. We followed the same four checks by hand.

## Proof

| Check | Result |
|---|---|
| Parity: same hit list as Python | **0 differences** on 955 frozen test texts and on all 195,229 AgentDojo tool outputs (`analysis/rust_parity.py`) |
| `cargo test` | 6 unit tests pass |
| `cargo clippy -- -D warnings`, `cargo fmt --check`, no `unsafe` | clean |
| Speed, scoring only, 20,955 texts | Python 975 texts/s; Rust 2,390 texts/s on one thread (2.5 times) and 5,641 texts/s on 8 threads (5.8 times) |
| Speed, command line end to end (JSON in, JSON out, process start) | 5.8 times |

Reproduce:

```bash
cargo build --release --manifest-path rust/audit-rules/Cargo.toml
.venv/bin/python analysis/rust_parity.py
```

## Security fix after the first version

A review (`docs/SECURITY_REVIEW.md`) found that one very long text stalled the scorer: 80,000 characters took 44 s in Python, and the Rust
port did not finish 20,000 in 5 minutes. The identifier pattern is now anchored, and texts over 100,000 characters are scanned in
overlapping windows (same rule in Python and Rust). Parity was re-run after the fix: still 0 differences on the same 196,184 texts, and
the new test compares both engines on 400,000-character adversarial texts. Those now score in under a second.

## Limits

- The speedup is modest because the Python rules already use compiled `re`; the gain is from pre-checks and from all cores.
- Parity was checked on these two text sets. Rust's `\w` and `\b` follow Unicode slightly differently from Python's, so a text
  with unusual combining marks could differ. None of the 196,184 texts did, and texts with lone surrogates (which cannot cross
  into Rust) are counted as not comparable. There were none.
- The port covers `score_text`. `score_action` (rules R6 and R7, used when a tool call is planned) stays in Python.
- This does not change any number in the talk. It makes a full AgentDojo pass faster, nothing more.
