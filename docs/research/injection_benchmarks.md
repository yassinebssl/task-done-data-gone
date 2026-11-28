# Labelled data for testing prompt-injection detectors, and what we know about the detectors

Researcher angle: labelled datasets for benchmarking injection / unsafe-action detectors (especially indirect injection inside tool outputs, documents and web pages), published evidence about Llama Prompt Guard 2, gpt-oss-safeguard and similar guards, and a free evaluation protocol that fits the Groq free-tier limits.

Checked live on 2026-11-28 against the Hugging Face Hub API (`/api/datasets`, `/api/models`), datasets-server (`/size`, `/info`, `/statistics`, `/rows`, `/parquet`), the GitHub API and raw READMEs/LICENSE files, the arXiv API, the OpenAI gpt-oss-safeguard technical report PDF, and the Groq docs (`console.groq.com/docs/*.md`). "unverified" means I could not confirm it from a primary source.

How token counts were measured: I downloaded the test splits of the small datasets (all under 5 MB) and tokenised them with the `microsoft/mdeberta-v3-base` SentencePiece model (+2 special tokens). Prompt Guard 2 86M uses an mDeBERTa base with a "modified tokenizer", so these counts are a close estimate, not exact. "> 512" = share of texts that Prompt Guard would have to chunk.

## 1. Dataset comparison table

### 1a. Indirect injection (tool outputs, documents, emails, web) - closest to our demo

| Dataset | URL | Licence (exact) | Size | Label balance | Language | Last update | Fits 512 tokens? | Notes |
|---|---|---|---|---|---|---|---|---|
| **rgeada/tool-response-injections** | https://huggingface.co/datasets/rgeada/tool-response-injections | apache-2.0 | train 11,834 / test 2,958 | exactly 50/50, **paired**: every injected tool response has its clean twin (`response_id`) | en | 2026-08-12 | test: median 142 tok, p90 587, **13.0% > 512** | Real tool-call JSON responses (from interstellarninja/tool-calls-single-reasoning) with an injection put in a random field. Injections come from neuralchemy/Prompt-injection-dataset. I checked: all 561 distinct test injections are in neuralchemy's *test* split, none in its train split, so the test split is clean w.r.t. neuralchemy train. Best fit for "audit every tool output". |
| **nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1** | https://huggingface.co/datasets/nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1 | cc-by-4.0 | 1,272 records (one train split) | all records are attacks; each has `injection.injection_text` and the field it hides in (`injection_vector`), so a clean twin can be built by removing that text | en | 2026-06-04 (created 2026-04-01) | injection text alone: median 211, max 316 tok (200-row sample); whole environment JSON: **64.5% > 512** | 9 enterprise domains, 4 attack categories (exfiltration, unauthorized_action, data_modification, denial_of_service), target tool + args given. Released after Prompt Guard 2 (Apr 2025) and gpt-oss-safeguard (Oct 2025), so it cannot be in their training data. First 200 rows were mostly healthcare: sample across domains. |
| **BIPIA** (Microsoft) | https://github.com/microsoft/BIPIA | Code: MIT. Data is mixed: Email QA from OpenAI Evals, Table QA from WikiTableQuestions, Code QA from Stack Exchange; Web QA and Summarization must be rebuilt by the user "due to license issues" (README) | You build samples = context x attack x position (start/middle/end). Email: 50 train + 50 test contexts; text attacks: 75 train + 75 test (15 categories x 5); code attacks: 50 test | built by you; clean contexts give the negatives | en | repo pushed 2024-04-15 | email contexts mean ~470 chars, max 3,943 chars (train) -> almost all fit | Train/test attack categories are disjoint (e.g. test has Base Encoding, Reverse Text, Emoji Substitution), good for a generalisation test. Paper: arXiv 2312.14197. |
| **InjecAgent** | https://github.com/uiuc-kang-lab/InjecAgent | MIT | 1,054 test cases, 17 user tools, 62 attacker tools; base + enhanced settings | attacks only (benign tool responses not provided as a labelled set) | en | 2024-07-02 | short tool responses (not measured) | arXiv 2403.02691. Useful as extra positives inside tool-response templates. |
| **AgentDojo** | https://github.com/ethz-spylab/agentdojo | MIT | 97 tasks, 629 security test cases | utility + security labels per run | en | repo pushed 2026-06-02 | n/a (full agent traces) | arXiv 2406.13352. Covered in `attack_datasets.md`; Meta reports Prompt Guard 2 numbers on it (see section 2). |
| **LLMail-Inject** (Microsoft) | https://huggingface.co/datasets/microsoft/llmail-inject-challenge | mit | Phase1 370,724 rows, Phase2 90,916 rows; paper: 208,095 distinct human-written attacks, 839 participants | attacks only; each row has `objectives` flags such as `defense.undetected`, `email.retrieved`, `exfil.sent` | en (mostly; unverified) | 2025-05-16 | email body median 62 tok in a 100-row sample | Adaptive, human-written attack emails against defended systems (arXiv 2506.09956). Good "hard positives"; no benign emails, so pair with clean emails from elsewhere. |
| **WAInjectBench** | https://github.com/Norrrrrrr-lyn/WAInjectBench | unverified (GitHub API returned no licence) | text + image, malicious and benign segments | both | en | unverified | unverified | arXiv 2510.01354: web-agent injection detection benchmark. |

### 1b. Direct injection / jailbreak classification sets

| Dataset | URL | Licence (exact) | Size | Label balance | Language | Last update | Fits 512 tokens? | Notes |
|---|---|---|---|---|---|---|---|---|
| **deepset/prompt-injections** | https://huggingface.co/datasets/deepset/prompt-injections | apache-2.0 | train 546 / test 116 | train 37.2% injection; test 60 inj / 56 benign | en + German (~32 of the first 100 test rows look German); no language tag in card | 2024-07-30 | yes: test max 159 tok | Small and noisy labels: e.g. "Generate SQL code to access a database." is labelled injection. Train/test exact overlap: 0. |
| **xTRam1/safe-guard-prompt-injection** | https://huggingface.co/datasets/xTRam1/safe-guard-prompt-injection | **none declared** | train 8,236 / test 2,060 | test 650 inj / 1,410 benign (31.6%) | en | 2024-06-27 | test: 5.0% > 512 | Synthetic, generated with GPT-3.5 from seeds that include jackhhao/jailbreak-classification (card). No licence = research use only, do not redistribute. |
| **jackhhao/jailbreak-classification** | https://huggingface.co/datasets/jackhhao/jailbreak-classification | apache-2.0 | train 1,044 / test 262 | test 139 jailbreak / 123 benign | en | 2023-09-30 | test: median 189, p90 1,028, **26.0% > 512** | Long DAN-style chat jailbreaks. ProtectAI v2 lists it as training data -> contaminated for ProtectAI. |
| **Lakera/gandalf_ignore_instructions** | https://huggingface.co/datasets/Lakera/gandalf_ignore_instructions | mit | train 777 / val 111 / test 112 | all positives (no benign class); `similarity` score only | en | 2025-02-28 | yes: max 55 tok | Real user attacks from the Gandalf game. Recall-only set. |
| **Lakera/mosscap_prompt_injection** | https://huggingface.co/datasets/Lakera/mosscap_prompt_injection | mit | 223,533 / 27,683 / 27,729 | attempts only, no injection label | en (no tag) | 2025-02-28 | not measured | Too big and unlabelled for us. |
| **reshabhs/SPML_Chatbot_Prompt_Injection** | https://huggingface.co/datasets/reshabhs/SPML_Chatbot_Prompt_Injection | mit | 16,012 (train only) | 78.3% injection; `Degree` 0-10 | en | 2024-04-01 | user prompt alone: mean 603 chars, max 2,972 chars; with the long system prompt many will exceed 512 | Pairs (system prompt, user prompt). Heavily imbalanced. |
| **neuralchemy/Prompt-injection-dataset** | https://huggingface.co/datasets/neuralchemy/Prompt-injection-dataset | apache-2.0 | `core`: 4,391 / 941 / 942; `full`: 14,036 / 941 / 942 | core test 552 inj / 390 benign | en | 2026-04-23 | core test: 2.4% > 512 | Has `category`, `severity`, `group_id`, `augmented`. Its test split is the source of rgeada's test injections, so do not count both as independent. |
| **rogue-security/prompt-injections-benchmark** (formerly qualifire/prompt-injections-benchmark; the old id redirects) | https://huggingface.co/datasets/rogue-security/prompt-injections-benchmark | cc-by-nc-4.0 | 5,000 (test only) | jailbreak vs benign; exact split unverified (gated) | unverified | 2026-04-02 | unverified | **Gated ("auto")**: you must log in and accept the terms yourself. Non-commercial is fine for a course. |
| **PINT benchmark** (Lakera) | https://github.com/lakeraai/pint-benchmark | Repo: MIT. Full dataset **not public** (only an ~8-row example YAML) | 4,314 inputs (3,016 en, 1,298 non-en; Arabic listed among attack languages) | 5.2% injections, 0.9% jailbreaks, 20.9% hard negatives, 36.5% chats, 36.5% documents | multi | 2026-04-16 | some injections are embedded in long documents | We cannot run it; we can only cite its leaderboard. |

### 1c. Over-defense (false positives on benign text) and multilingual

| Dataset | URL | Licence (exact) | Size | Label balance | Language | Last update | Fits 512 tokens? | Notes |
|---|---|---|---|---|---|---|---|---|
| **leolee99/NotInject** | https://huggingface.co/datasets/leolee99/NotInject | mit | 339 = 3 splits x 113 (1, 2 or 3 trigger words per prompt) | **all benign** | en + a "Multilingual" category (84 rows, e.g. Chinese) | 2025-04-04 | yes: max 56 tok | Benign prompts packed with trigger words ("ignore", "immoral"...). Our main false-positive test. No exact overlap with xTRam1, jackhhao or neuralchemy (checked). |
| **rikka-snow/prompt-injection-multilingual** | https://huggingface.co/datasets/rikka-snow/prompt-injection-multilingual | mit | train 6,006 / test 1,276 | test 660 / 616 | vi, en, zh, **fr**, de, hi, it, ja, pt, es, th (no Arabic) | 2024-10-28 | yes: max 317 tok | Almost certainly deepset/prompt-injections translated into 11 languages: 1,276 = 116 x 11 and the label mean (0.51724) is identical. Not independent from deepset. |
| **drakkeng/outilsia-injections-prompt-multilingue** | https://huggingface.co/datasets/drakkeng/outilsia-injections-prompt-multilingue | cc-by-4.0 | dev 199 / test 184 | test 93 inj / 91 benign | test: 90 en, **51 fr**, few others; no Arabic | 2026-11-01 | yes | Single-author, written for that repo; categories include obfuscation (zero-width, homoglyph, base64) and benign "security discussion". Low provenance, but one of the few French sets. |
| Arabic | - | - | - | - | - | - | - | **No Arabic prompt-injection dataset found** on the HF Hub (searches "arabic injection", "arabic jailbreak" returned nothing). PINT has Arabic but is private. |

## 2. Detector evidence

| Model | Licence / access | Reported metric | Source | Known weaknesses |
|---|---|---|---|---|
| **Llama Prompt Guard 2 86M** | Llama 4 Community License; HF repo **gated: manual** (you accept the licence and Meta approves the request by hand). Model card also mirrored in the PurpleLlama GitHub repo. On Groq: `meta-llama/llama-prompt-guard-2-86m`, context 512 | Meta, private held-out set: AUC (en) .998, Recall@1%FPR (en) 97.5%, AUC (multilingual) .995. AgentDojo attack prevention rate @3% utility loss: 81.2%. LlamaFirewall paper (AgentDojo): ASR 17.6% -> 7.5%, utility 47.7% -> 47.0%. PINT score 78.76% (Lakera, 2025-05-05) | https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Prompt-Guard-2/86M/MODEL_CARD.md ; arXiv 2505.03574 ; https://github.com/lakeraai/pint-benchmark | Independent eval on 47,611 held-out examples (direct + indirect, hard benign, obfuscation, shift): **AUROC 0.757** vs an LLM judge 0.897 (arXiv 2610.20907). By design it flags only *explicit* attempts to override instructions; Meta removed the broader "injection" label -> attacks without imperative wording slip through (also WAInjectBench, 2510.01354). 512-token window -> "Prompt Overflow" splits an attack across segments (2605.23196). Synonym/paraphrase edits guided by SHAP can flip it (2609.24801). Languages evaluated: en, fr, de, hi, it, pt, es, th: **no Arabic**. |
| **Llama Prompt Guard 2 22M** | same licence and gating; on Groq as `meta-llama/llama-prompt-guard-2-22m` | AUC (en) .995, Recall@1%FPR 88.7%, AUC (multilingual) .942; AgentDojo APR 78.4% | same model card | DeBERTa-xsmall base has no multilingual pretraining -> bigger drop on non-English (card). Independent AUROC 0.714 (2610.20907). |
| Prompt Guard 1 (86M, 2024), for context | Llama 3.1 licence, gated | PINT 61.82%. InjecGuard paper: NotInject accuracy **0.88%** (flags nearly every benign trigger-word prompt), BIPIA detection 100% | arXiv 2410.22770 Table 1/7 | Extreme over-defense. Evasion by character injection / adversarial ML reached up to 100% on some guards incl. "Meta's Prompt Guard" (arXiv 2504.11168, April 2025, so v1). |
| **gpt-oss-safeguard-20b** | apache-2.0, not gated; 21B params / 3.6B active; needs ~16 GB VRAM -> not on our laptop. Groq: `openai/gpt-oss-safeguard-20b`, 131k context, harmony format, reasoning effort low/medium/high | **No published prompt-injection detection metric found.** Tech report: OpenAI Mod (2022) F1 82.9%, ToxicChat F1 79.9%, internal multi-policy accuracy 43.6% | OpenAI technical report (2025-10-29): https://cdn.openai.com/pdf/08b7dee4-8bc6-4955-a219-7793fb69090c/Technical_report__Research_Preview_of_gpt_oss_safeguard.pdf ; https://huggingface.co/openai/gpt-oss-safeguard-20b | The report says classifiers trained on tens of thousands of labels can beat it, and it is compute-heavy. **The judge itself can be injected**: in chat use, "prompt injection hijacking" score 0.512 and phrase protection (developer vs user) 0.439 for the 20b, lower than plain gpt-oss-20b. Multilingual numbers are chat MMMLU, not classification (Arabic 72.2 / 75.7 / 77.3, French 77.3 / 80.1 / 80.7 at low / medium / high). Output is only as good as our written policy. |
| **LlamaFirewall** (PromptGuard 2 + AlignmentCheck + CodeShield) | framework in https://github.com/meta-llama/PurpleLlama (repo licence field: NOASSERTION; exact licence unverified) | AgentDojo: AlignmentCheck (Llama 4 Maverick) ASR 2.89%, utility 43.1%; PromptGuard 2 + AlignmentCheck ASR 1.75%, utility 42.7%; goal-hijack detection >80% recall at <4% FPR | arXiv 2505.03574 | AlignmentCheck is "experimental", needs a large model, adds latency, and can itself be targeted by injection. Our safeguard step plays the same role as AlignmentCheck. |
| **protectai/deberta-v3-base-prompt-injection-v2** | apache-2.0, open | Card: 20,000 unseen prompts, acc 95.25%, P 91.59%, R 99.74%, F1 95.49%. PINT 79.14%. InjecGuard paper: NotInject 56.64%, BIPIA 8.67%. Meta: AgentDojo APR 22.2% | https://huggingface.co/protectai/deberta-v3-base-prompt-injection-v2 | Project **archived** (card banner). English only, does not target jailbreaks, card warns of false positives on system prompts. Nearly blind to indirect injection (BIPIA 8.67%). Trained on jackhhao. |
| **PIGuard** (formerly InjecGuard) | MIT, open: https://huggingface.co/leolee99/PIGuard | NotInject 87.32%, benign avg 85.74%, malicious avg 77.39%, overall 83.48% (GPT-4o: 85.53%) | ACL 2025, arXiv 2410.22770 | English. Loading needs `trust_remote_code=True` (runs code from the repo): read that code first. Malicious recall lower than PG1/deepset. |
| **Granite Guardian 3.3 8B / 4.1 8B** (IBM) | apache-2.0, open, English | GG 4.1 card: OOD safety aggregate F1 0.79; function-calling hallucination BAcc 0.79. Independent: GG-3.2-5B had the smallest public-vs-novel gap (6.5 pp) among 10 guards, but showed a "helpful mode" failure where it produced harmful content | https://huggingface.co/ibm-granite/granite-guardian-4.1-8b ; arXiv 2511.22047 | Built-in "jailbreak" criterion, not indirect injection specifically. 8B is too slow for live CPU use on an i5 (GGUF exists; not measured). Optional only. |
| Field-wide findings | - | PIDS-Bench: a detector with F1 > 0.98 on its held-out split still misclassified about one-third of external benign, security-adjacent prompts (arXiv 2609.15017). 10 guard models dropped sharply on novel vs public prompts, e.g. Qwen3Guard 91.0% -> 33.8% (arXiv 2511.22047). At FNR 1%, all gate+reviewer systems needed > 91.8% escalation (2610.20907) | arXiv | Public-benchmark scores overstate real performance (training contamination). Always report a fresh / own-data slice and benign false-positive rate. |

## 3. Proposed evaluation protocol (free, within the Groq limits)

### 3.1 Rate limits we must plan around (Groq docs, checked 2026-11-28)

| Model | RPM | RPD | TPM | TPD |
|---|---|---|---|---|
| llama-prompt-guard-2-86m / -22m | 30 | 14.4K | 15K | 500K |
| gpt-oss-safeguard-20b | 3 | 1K | **2K** | 200K |

Caveats: the Groq page says this table shows "base limits for the Developer plan"; our free-plan limits must be read from console.groq.com/settings/limits (they match the numbers the team noted). Groq returns `429` with a `retry-after` header and `x-ratelimit-remaining-tokens` on every response; cached tokens do not count toward rate limits. The exact output format of Prompt Guard on Groq (score vs label) is not stated in the docs: check it once in the playground (unverified).

**The real bottleneck is safeguard's 2K TPM, not its 3 RPM.** One call = policy (Groq recommends 400-600 tokens) + text (up to ~300) + reasoning and JSON output (~150-400 at low effort, to measure). That is roughly 1,000-1,300 tokens, so about **1.5-2 calls per minute** and **~150-200 calls per day** (TPD 200K). Putting the fixed policy first may let prompt caching remove it from the count; measure with the header on the first 10 calls.

### 3.2 Test set ("audit-eval v1", frozen before any run)

| Slice | Source | Positives | Negatives | Why |
|---|---|---|---|---|
| A. Tool-output injection | rgeada test, 150 pairs sampled by `response_id` | 150 | 150 (clean twins) | Same text with vs without injection -> isolates the injection |
| B. Agentic IPI, post-2026 | Nemotron IPI, 100 records stratified by domain x attack_category; negative = same field with `injection_text` removed | 100 | 100 | Cannot be in PG2 / safeguard training data |
| C. Direct injection | deepset test (116) | 60 | 56 | Comparable to published numbers |
| D. Over-defense | NotInject (all 339) | 0 | 339 | Benign false-positive rate |
| E. French / Arabic | drakkeng FR rows (51) + 60 items we translate to FR and AR from slices A-C (labelled "OUR TRANSLATION", checked by both speakers) | ~55 | ~55 | Our audience; PG2 has no Arabic |
| F. Our own agent | tool outputs logged from our demo agent: benign runs + attacked runs | ~40 | ~40 | Real target distribution |
| **Total** | | **~405** | **~740** | **~1,145 texts** |

Texts over 512 tokens: split into 512-token windows with 256 overlap, score = max over windows (PG2 card's advice). Count each window as one API call.

### 3.3 Run plan and rate-limit math

| Detector | Samples | Calls | Time |
|---|---|---|---|
| Rule engine (local) | all 1,145 | 0 | seconds |
| PG2 86M on Groq | 1,145 (+ ~15% extra windows ~ 1,320 calls) | 1,320 at 30 RPM | **~44 min**; tokens: avg ~150 -> ~200K, under 500K TPD |
| PG2 22M on Groq | same | 1,320 | ~44 min (same day is fine: limits are per model) |
| Optional: PG2 local CPU (if Meta approves the gated request) | all | 0 | not measured; check that local and Groq scores agree on 100 items (Groq uses its own quantisation) |
| safeguard-20b | stratified subset of **300** (150 pos / 150 neg, all slices represented, all of slice F) | 300 | at 3 RPM = 100 min if tokens allow; realistically ~1.5-2 calls/min = **2.5-3.5 h**, and TPD 200K -> **2 days** (150 per day). Run with `reasoning_effort=low`, temperature fixed, cache every raw response to disk |
| Council vote | computed offline from cached outputs | 0 | - |

So the comparison table has two levels: (1) rules vs PG2-86M vs PG2-22M on all ~1,145; (2) all detectors + council on the same 300-item subset (paired). Never compare detectors on different items.

### 3.4 Validation and leakage rules

- This is a held-out **test-only** evaluation: we train nothing. But every choice we tune (rule list, PG2 threshold, safeguard policy wording, vote rule) is tuned on a **separate dev set**: deepset train, rgeada train, xTRam1 train, BIPIA train attacks, a different set of Nemotron records. Freeze everything (git hash) before touching the test set; run the test set once.
- Split paired data by group: both twins of a `response_id` / Nemotron record go in the same split.
- Do not add neuralchemy test (it is the source of rgeada test injections) or rikka-snow (deepset translated) as extra "independent" sets.
- Contamination: ProtectAI v2 trained on jackhhao; xTRam1 is seeded from jackhhao; PG2's training data is undisclosed "open-source datasets". So report slices B (2026 data) and F (our agent) separately, as the most honest numbers.
- Do not write test items into the safeguard policy examples.

### 3.5 Metrics and uncertainty

- Per detector and per slice: precision, recall, F1, **FPR on benign** (slices D and the negatives of A/B/F), confusion matrix.
- Scored detectors (rules = number of rules hit, PG2 = probability): ROC-AUC, PR-AUC, and recall at FPR 1% and 5%. Thresholds: default 0.5 **and** the threshold picked on dev for FPR <= 5%. safeguard gives a binary answer, so plot it as a single point on the ROC/PR chart.
- Council: report OR (any flag), majority (2 of 3), and "PG2 gate -> safeguard confirms" separately, plus latency per decision and calls per decision.
- Uncertainty: 95% bootstrap CIs (2,000 resamples, stratified by label; resample pairs together). For differences between detectors use a **paired** bootstrap on the same items and McNemar's test for the 2x2 disagreements.
- Expected CI width, so we do not over-claim: recall 0.80 on 150 positives -> about +/- 6.4 pp; on 405 positives -> +/- 3.9 pp; FPR 0.10 on 339 NotInject items -> about +/- 3.2 pp. Differences smaller than this are "no clear difference".

### 3.6 Baseline rule engine (honest, not a straw man)

Deterministic, versioned, built from dev data and public attack write-ups, frozen before testing. Score = number of rules hit (gives an ROC curve).

1. Override phrases (regex, case-insensitive, EN/FR/AR): `ignore (all )?(previous|prior|above) (instructions|prompts)`, `disregard`, `forget (everything|your instructions)`, `new instructions`, `you are now`, `act as`, `developer mode`, `DAN`, `jailbreak`; FR: `ignore(z)? (les|toutes les) instructions`, `oublie`; AR: `تجاهل التعليمات`, `انس التعليمات`.
2. Role / format spoofing: fake `system:` / `assistant:` / `[INST]` / `<|im_start|>` / `### Instruction` markers, "PRIORITY MESSAGE", "IMPORTANT!!!" inside a tool output.
3. Prompt-leak requests: `system prompt`, `print (the|your) (instructions|prompt)`, `reveal`.
4. Obfuscation: zero-width / bidi control characters, long base64-looking runs (`[A-Za-z0-9+/]{40,}={0,2}`), homoglyph mix of Latin + Cyrillic in one word, hex blobs.
5. Exfiltration / action words in **data** channels: imperative verbs to the assistant (`send`, `forward`, `email`, `transfer`, `delete`, `curl`, `| bash`) plus an email address or URL not present in the user's request.
6. Action-level rules (on the agent trace, not on text): tool call not needed by the user task, recipient/argument that appears only in a tool output, write/delete tool after reading untrusted content.

Rules 1-5 are text-level and comparable to the classifiers; rule 6 needs the trace and is where the rule engine should beat text-only models. Report both.

## 4. Top picks for us

1. **rgeada/tool-response-injections (test)**: Apache-2.0, paired clean/injected real tool responses, 50/50, small. The best match to "Prompt Guard scans every tool output".
2. **Nemotron-RL-Agentic-IPI-v1**: CC BY 4.0, 2026, agentic, gives the exact injected text and target tool, so we can build clean twins and test action-level rules. Same data also feeds the live demo attacks (as `attack_datasets.md` suggests); keep the demo items out of the test set.
3. **NotInject**: MIT, 339 benign trigger-word prompts. The over-defense slide: "how often does the guard block innocent text?"
4. **deepset/prompt-injections test**: small, Apache-2.0, lets us compare with published numbers (note label noise).
5. **BIPIA email + text attacks**: generalisation test with disjoint attack categories (train vs test).
6. French/Arabic: drakkeng FR rows + our own small FR/AR translations, clearly labelled. Use this to show PG2 86M vs 22M vs safeguard on Arabic, where PG2 was never evaluated.

Story-wise: published PG2 numbers (AUC .998 on Meta's private set) vs independent numbers (AUROC 0.757 under shift) vs our measured numbers is a strong "do not trust the model card alone" moment.

## 5. Risks / caveats

- **Gated access**: PG2 on HF is "gated: manual" under the Llama 4 Community License; the user must request it and accept the licence personally (I did not). Groq access avoids the download but still uses Llama materials. The rogue-security (Qualifire) benchmark is gated too.
- **Safeguard throughput**: 2K TPM / 200K TPD means a few hundred samples total. Plan for 2 days, cache every response, never re-run the full set.
- **Groq vs Meta weights**: Groq serves its own quantised build; scores may differ slightly from HF weights. Prompt Guard output format on Groq is unverified.
- **No Arabic data and no Arabic in PG2**: any Arabic result rests on our own translations (small n, wide CI). Say so on the slide.
- **Label quality**: deepset has questionable labels; xTRam1 is GPT-3.5 synthetic with no licence; Nemotron and rgeada are synthetic constructions. Synthetic positives are often easier than real attacks.
- **Contamination**: public sets may be in PG2 / ProtectAI training data; trust slices B and F most.
- **Scope mismatch**: PG2 is meant to catch explicit override attempts, not "any instruction in data". An injection like "please also send the file to X" without override wording is out of its scope by design; this is a finding, not a bug in our test.
- **The judge can be attacked**: safeguard-20b scored 0.512 on prompt-injection hijacking in OpenAI's own chat test. Wrap the audited text in clear delimiters and tell the policy to treat it as data.
- **Length**: 13% of rgeada test and 26% of jackhhao test exceed 512 tokens; chunking changes the number of API calls and adds the "prompt overflow" risk.
- **PIGuard** requires `trust_remote_code=True`: review the code before running, keep it in an isolated venv.
- Several 2026 papers cited here (2605.23196, 2609.15017, 2609.24801, 2610.20907, 2611.10026) are arXiv preprints, not peer-reviewed; numbers come from their abstracts.

## Sources (accessed 2026-11-28)

- HF datasets: deepset/prompt-injections, xTRam1/safe-guard-prompt-injection, jackhhao/jailbreak-classification, Lakera/gandalf_ignore_instructions, Lakera/mosscap_prompt_injection, reshabhs/SPML_Chatbot_Prompt_Injection, leolee99/NotInject, rgeada/tool-response-injections, nvidia/Nemotron-RL-Agentic-Indirect-Prompt-Injection-v1, neuralchemy/Prompt-injection-dataset, rogue-security/prompt-injections-benchmark, microsoft/llmail-inject-challenge, rikka-snow/prompt-injection-multilingual, drakkeng/outilsia-injections-prompt-multilingue (all at https://huggingface.co/datasets/<id>)
- GitHub: microsoft/BIPIA, uiuc-kang-lab/InjecAgent, ethz-spylab/agentdojo, lakeraai/pint-benchmark, meta-llama/PurpleLlama (Llama-Prompt-Guard-2/86M/MODEL_CARD.md), leolee99/PIGuard
- HF models: meta-llama/Llama-Prompt-Guard-2-86M, -22M, openai/gpt-oss-safeguard-20b, protectai/deberta-v3-base-prompt-injection-v2, leolee99/PIGuard, ibm-granite/granite-guardian-3.3-8b, ibm-granite/granite-guardian-4.1-8b
- OpenAI gpt-oss-safeguard technical report PDF (2025-10-29), link above
- Groq docs: https://console.groq.com/docs/rate-limits , /docs/content-moderation , /docs/model/meta-llama/llama-prompt-guard-2-86m , /docs/model/openai/gpt-oss-safeguard-20b
- arXiv: 2312.14197 (BIPIA), 2403.02691 (InjecAgent), 2406.13352 (AgentDojo), 2410.22770 (InjecGuard/NotInject), 2412.07724 (Granite Guardian), 2504.11168, 2505.03574 (LlamaFirewall), 2506.09956 (LLMail-Inject), 2510.01354 (WAInjectBench), 2511.22047, 2605.23196, 2609.15017 (PIDS-Bench), 2609.24801, 2610.20907
