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
