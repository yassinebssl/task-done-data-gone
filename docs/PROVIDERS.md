# Free API providers for the live demo

Checked 2026-11-28 on each provider's own docs pages (not aggregator blogs, which disagreed with each other).
Limits change often: re-check the console limits page of each account before the talk.

## What we need
1. **Agent brain**: a strong model with reliable tool calling, fast enough that a live step takes 1-3 s.
2. **Audit detectors**: models built to spot prompt injection and policy violations in tool outputs and actions.
3. **Free**, works on the EliteBook (everything runs in the cloud; the laptop only runs the app).

## Findings

| Provider | Free models that matter for us | Free limits (official page) | Notes |
|---|---|---|---|
| **Groq** (console.groq.com/docs/rate-limits, /docs/models) | `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b` (tool use); **`meta-llama/llama-prompt-guard-2-86m`** and **`-22m`** (prompt-injection / jailbreak classifiers); **`openai/gpt-oss-safeguard-20b`** (policy-following safety reasoner) | gpt-oss-120b, qwen3.8-27b: 30 RPM, 1K RPD, **8K TPM**, 200K TPD. Prompt Guard 2: 30 RPM, 14.4K RPD, 15K TPM. Safeguard: 3 RPM, 1K RPD, 2K TPM | Very fast (gpt-oss-120b ~500 tok/s). OpenAI-compatible API. 8K TPM is tight for a multi-step agent with long context. Safeguard at 3 RPM is too slow to check every step live. |
| **Google Gemini** (ai.google.dev/gemini-api/docs/pricing) | Free tier: `gemini-4-hydrogen`, `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite` | Per-model RPM/RPD shown only in the AI Studio rate-limit page of your project | Strongest free models. Free tier content **is used to improve Google's products** (data-ethics point: send only fake data). Gemini 4 Carbon/Argon/Neon and 3.1 Pro are paid only. |
| **OpenRouter** (openrouter.ai/api/v1/models) | 13 free models, 12 with tool support: `nvidia/nemotron-3-ultra-550b-a55b:free`, `google/gemma-4-31b-it:free`, `nvidia/nemotron-3.5-super-vl:free`, `openrouter/free` router | Per-account limits on `:free` models (third-party reports: about 20 RPM, 50/day without credit; not confirmed on an official page) | Good backup brain; daily cap too low to rehearse a lot. |
| **Cerebras** (inference-docs.cerebras.ai) | gpt-oss-120b, qwen-3.8-27b | Only a one-time **$5 free-trial credit**, not an ongoing free tier | Skip. |
| Mistral | none confirmed free on the docs page | - | Skip. |

## Recommendation

- **Agent brain: Gemini free tier** (`gemini-3.8-flash`, or `gemini-4-hydrogen` if its free RPM is enough).
  Strong tool calling, no 8K TPM squeeze. Backup brain: **Groq `gpt-oss-120b`** (same OpenAI-style tools API, very fast).
  Second backup: OpenRouter `nvidia/nemotron-3-ultra-550b-a55b:free`. Last resort: REPLAY of a recorded real run.
- **Audit detectors (the "council" that judges every step), mostly on Groq:**
  1. Rule engine (ours, deterministic, explainable): unsafe tool, missing rationale, data leaving to an unknown address,
     tool call with no decision trace (AgentSec / prof step 5).
  2. **Llama Prompt Guard 2 86M** on every tool output (fast classifier, 30 RPM).
  3. **gpt-oss-safeguard-20b** as the "judge" that writes a plain-English verdict for the flagged step only (3 RPM is fine for that).
  This is the llm-council idea applied to auditing: several independent judges, then an aggregate verdict.
  It also gives the AI-modelling part of the grade a real comparison: rules (baseline) vs Prompt Guard vs safeguard vs the
  combined vote, measured on a labelled attack dataset (to find in the research step).
- Using two providers means one API failure does not kill the demo.

## Accounts the user must create (we never handle passwords or keys in chat)
- Google AI Studio key -> `GEMINI_API_KEY`
- Groq console key -> `GROQ_API_KEY`
- (optional) OpenRouter key -> `OPENROUTER_API_KEY`
Keys go in a local `.env` file that is git-ignored and never shown on slides.

## Sources
- https://console.groq.com/docs/rate-limits
- https://console.groq.com/docs/models
- https://ai.google.dev/gemini-api/docs/pricing
- https://ai.google.dev/gemini-api/docs/rate-limits
- https://openrouter.ai/api/v1/models
- https://inference-docs.cerebras.ai/support/rate-limits
