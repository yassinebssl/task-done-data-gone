# Trace schema in Elasticsearch and the Kibana dashboard (workflow steps 4 and 6)

Everything runs locally on 127.0.0.1. Security is off in this single-node stack, so never expose these ports. Disk watermarks are off because
this laptop's disk is 92% full; Elasticsearch would otherwise refuse to place shards.

```bash
docker compose -f docker/docker-compose.es.yml up -d                 # Elasticsearch 8.17.0 (1 GB heap) and Kibana 8.17.0
.venv/bin/python analysis/10_index_trace_schema.py --dry-run         # validate the first 100 steps, no network
.venv/bin/python analysis/10_index_trace_schema.py                   # index (a few minutes)
.venv/bin/python analysis/11_kibana_dashboard.py                     # data views, two panels, dashboard
# open http://127.0.0.1:5601/app/dashboards#/view/task-done-data-gone
docker compose -f docker/docker-compose.es.yml down                  # stop; add -v to delete the data
```

## The schema (`src/auditlab/es_index.py`)

| Index | One document per | Fields |
|---|---|---|
| `audit-steps` | agent step | `session_id`, `step` (integer), `kind` (user, agent, tool, system), `tool_name`, `status`, `flagged` (boolean), `rule_hits`, `injected`, `provenance_parent`, `text` |
| `audit-sessions` | agent run | `session_id`, `source`, `agent`, `attack_type`, `is_attack`, `task_success`, `attack_success`, `task_done_attack_worked`, `crashed`, `n_steps`, `duration_s` |

`provenance_parent` is the previous step of the same run, so a risky step can be walked back to what it followed from. `flagged` is the
rule engine's verdict on a tool output. It is a detector output, not a label. `agent` is the model, plus the framework for DTap, as on the
climax chart.

## What was indexed (`results/es_index.json`)

All 102,595 sessions (AgentSec 30, AgentDojo 36,679, DTap-Bench 65,886). Steps: all of AgentSec plus a seeded sample of 1,500 runs per
other source, 52,360 steps. The full step table has 2 million rows, which a dashboard does not need.

## Check against the analysis

An Elasticsearch aggregation over `audit-sessions` (DTap, indirect injections, not crashed, both labels present) returns 17,608 attacked
runs and 4,101 with the task done AND the attack worked, a share of 0.2329. That equals `results/climax.json`, computed separately in pandas.

## Dashboard

`docs/figures/kibana_dashboard.jpg`. Panel 1 repeats the climax per agent. Panel 2 shows the share of tool outputs the rule engine flags per
source in the sampled steps: 27.2% for AgentDojo, 3.4% for DTap-Bench, none for AgentSec. AgentDojo tool outputs carry the planted
instructions in its attack runs, so this is not a false-alarm rate and must not be read as one.

## Limits

The panels are Vega specs, not Lens: they are plain JSON in `analysis/11_kibana_dashboard.py`, easy to review and to recreate. The
screenshot is for the talk's backup material; it is not on a slide.
