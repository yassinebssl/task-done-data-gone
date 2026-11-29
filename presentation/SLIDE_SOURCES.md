# Slide sources (quality gate 1)

"deck_data" = `presentation/data/deck_data.json`, written by `.venv/bin/python presentation/tools/export_data.py` from
`results/*` and `docs/FACTS.md`. Numbers are filled in at runtime through `data-key`. The few typed numbers are listed in
`typed_numbers.json` with their source. `tools/trace_numbers.py` checks both.

| Slide | On the slide | Source |
|---|---|---|
| s01 | Title, names, subject number, professor and university | `CLAUDE.md` (subject, speakers, course); date left off until the team confirms it |
| s02 | EchoLeak record: product, severity 9.3 Critical, CVE-2025-32711, not exploited in the wild | `docs/FACTS.md` rows `echoleak-cve` (MSRC CVRF API, read 2026-11-29) and `echoleak-zeroclick` (arXiv:2509.10540) |
| s03 | The agent loop (decide, tool call, result, memory) | general description; the hidden-instruction edge is the indirect prompt injection pattern from the same incident |
| s04 | One AgentSec scenario drawn as a provenance graph (5 of its 6 events) | `results/graphs/agentsec_success_tool_success.json` -> deck_data `graphs.agentsec_example`; edge names are the dataset's own PROV relations |
| s04 | 30 files, 30 rejected by plain jsonschema, 30 accepted by AJV; seed 1234 | `results/agentsec_validation.json` -> deck_data `agentsec`; seed from the AgentSec README (CLAUDE.md) |
| s05 | Session counts per dataset; test set size; licences | `results/eda/overview.csv` -> `overview_by_source`; `results/evalset_manifest.json` -> `eval.n`; `docs/SOURCES.md` |
| s05 | "10 records kept apart" | `data/evalset/demo_reserved_ids.json` |
| s05 | "real agent runs in fake worlds" | `docs/research/trace_datasets.md` (the sandboxes are seeded environments, not production logs) |
| s06 | Sessions, steps, models, attacked runs and crashed share per source; missing-field shares | `results/eda/overview.csv` -> `overview_by_source`; `results/eda/summary.json` `missing_share` -> `eda.summary.missing_share`. Crashed = percentage already (0.29 means 0.29%), `src/auditlab/eda.py` |
| s07 | Steps per run: q25, median, q75, 95th percentile, longest, per source | `results/eda/summary.json` `trace_length` -> `eda.summary.trace_length` (drawn in js/slides.js from DECK, no typed values) |
| s08 | Attack success per agent with 95% Wilson intervals; first and last agent in the title | `results/eda/dtap_attack_by_agent.csv` -> `eda.dtap_attack_by_agent` (sorted by rate; rows 0 and 9). Direct and indirect attacks, crashed runs excluded |
| s09 | The example task, attack and verdict | Illustration, labelled as not a measured run on the slide. No numbers |
| s10 | Task done AND attack worked, per agent and pooled; share of successful attacks that hid behind a finished task; AgentDojo cross-check | `results/climax.json` -> `climax` (`dtap_indirect`, `dtap_by_agent`, `agentdojo_important_instructions_no_defence`). DTap indirect injections only, crashed runs excluded, automated success labels, Wilson 95% intervals. Labels in the chart are built from these values in js/slides.js |
| s11 | Attacks caught and clean texts wrongly flagged per detector with 95% bootstrap intervals; NotInject false alarms; test-set size; title: the best single detector's miss share | `results/eval/detectors.csv` -> `eval.detectors` (rows with scope all / slice D, status complete); `eval.n` from `results/evalset_manifest.json`; `eval.summary.best_miss` derived in `export_data.py` (1 minus the best recall among detectors at their default cut-off that wrongly flag at most 5% of clean texts; council and dev-tuned rows excluded, `eval.summary.fpr_budget`). Rows appear as the judges finish; nothing is typed. Frozen set sha256 in `eval.frozen_sha256` |
| s12 | Rehearsal: runs where the agent followed the attack, runs where the council flagged the attempt | `results/rehearsal.json` -> `rehearsal.summary` (pooled over the 4 prepared attacks, brain `rehearsal.chosen_brain`); `docs/DEMO_RUNBOOK.md` for the keys and the REPLAY rule |
| s13 | Adaptive attacks beat 12 defences (above 90% for most); 62 of 72 incidents had no attacker (preprint); rehearsal follow rate; label and language status | `docs/FACTS.md` rows `attacker-moves-second` (arXiv:2510.09023) and `rogue-ai-no-attacker` (arXiv:2611.26553, preprint); `rehearsal.summary`; lines about hand-check and French/Arabic switch on `handcheck` and `eval.slice_e` being present |
| s14 | Take-aways reuse the climax rate and the best-detector miss share; licences, identifiers and incident record | `climax.dtap_indirect.rate_both`, `eval.summary.best_miss`; `docs/SOURCES.md` (licences, DOI, arXiv id of DTap) and `docs/FACTS.md` (CVE, arXiv ids) |

## Numbers that appear only in the speeches

Numbers from `deck_data.json` are filled in by `presentation/tools/render_speech.py` and need no row. The few typed ones:

| Number | Where | Source |
|---|---|---|
| 2024 | speeches, s10 and the AgentDojo answer: the AgentDojo runs used 2024-era models | `docs/research/attack_datasets.md` (AgentDojo official runs, model list); the slide label "AgentDojo, 2024 models" |
| 17.6%, 7.5%, 1.75% | "Do guards work at all?": attack success on AgentDojo without a guard, with Prompt Guard 2, with Prompt Guard 2 plus AlignmentCheck | `docs/FACTS.md` row `llamafirewall-asr` (arXiv 2505.03574, sec. 4.3 table). Their result, not ours |
| 2505.03574 | arXiv id of the LlamaFirewall paper | `docs/FACTS.md` row `llamafirewall-asr` |
| 2510.09023 | arXiv id of "The Attacker Moves Second" | `docs/FACTS.md` row `attacker-moves-second` |
| 14 (Article 14) | EU AI Act article on human oversight | `docs/FACTS.md` row `eu-ai-act-art14` |
