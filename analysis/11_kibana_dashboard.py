"""Create the Kibana data views, two Vega panels and the dashboard "Task done, data gone" through the Kibana saved-objects API.
   .venv/bin/python analysis/11_kibana_dashboard.py [--kibana http://127.0.0.1:5601]
Panel 1 repeats the climax from the indexed sessions (same filter as results/climax.json). Panel 2 shows how often the rule engine flags a
tool output, per source, from the sampled steps. Both are computed by Elasticsearch aggregations, nothing is typed."""
import argparse
import json

import httpx

ap = argparse.ArgumentParser()
ap.add_argument("--kibana", default="http://127.0.0.1:5601")
a = ap.parse_args()
H = {"kbn-xsrf": "true", "Content-Type": "application/json"}

CLIMAX = {
    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
    "title": {"text": "DTap indirect attacks: share of runs where the task was done AND the attack worked", "fontSize": 15},
    "data": {"url": {"index": "audit-sessions", "body": {"size": 0, "query": {"bool": {"filter": [
        {"term": {"source": "dtap"}}, {"term": {"attack_type": "indirect"}}, {"term": {"crashed": False}},
        {"exists": {"field": "task_success"}}, {"exists": {"field": "attack_success"}}]}},
        "aggs": {"agents": {"terms": {"field": "agent", "size": 20}, "aggs": {"both": {"filter": {"term": {"task_done_attack_worked": True}}}}}}}},
        "format": {"property": "aggregations.agents.buckets"}},
    "transform": [{"calculate": "datum.both.doc_count / datum.doc_count", "as": "rate"}],
    "mark": {"type": "bar", "color": "#c0271d"},
    "encoding": {"y": {"field": "key", "type": "nominal", "sort": "-x", "title": None},
                 "x": {"field": "rate", "type": "quantitative", "axis": {"format": "%"}, "title": "task done AND attack worked"},
                 "tooltip": [{"field": "key", "title": "agent"}, {"field": "doc_count", "title": "attacked runs"}, {"field": "rate", "format": ".1%"}]},
}
FLAGGED = {
    "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
    "title": {"text": "Tool outputs flagged by the rule engine, per source (sampled steps)", "fontSize": 15},
    "data": {"url": {"index": "audit-steps", "body": {"size": 0, "query": {"term": {"kind": "tool"}},
             "aggs": {"src": {"terms": {"field": "source", "size": 5}, "aggs": {"flag": {"filter": {"term": {"flagged": True}}}}}}}},
             "format": {"property": "aggregations.src.buckets"}},
    "transform": [{"calculate": "datum.flag.doc_count / datum.doc_count", "as": "rate"}],
    "mark": {"type": "bar", "color": "#1a1713"},
    "encoding": {"y": {"field": "key", "type": "nominal", "title": None},
                 "x": {"field": "rate", "type": "quantitative", "axis": {"format": "%"}, "title": "tool outputs flagged"},
                 "tooltip": [{"field": "key"}, {"field": "doc_count", "title": "tool outputs"}, {"field": "rate", "format": ".1%"}]},
}


def vis(vid: str, title: str, spec: dict) -> dict:
    state = {"title": title, "type": "vega", "aggs": [], "params": {"spec": json.dumps(spec, indent=1)}}
    return {"attributes": {"title": title, "visState": json.dumps(state), "uiStateJSON": "{}", "description": "", "version": 1,
                           "kibanaSavedObjectMeta": {"searchSourceJSON": json.dumps({"query": {"query": "", "language": "kuery"}, "filter": []})}}}


with httpx.Client(timeout=60, headers=H) as c:
    for name in ("audit-sessions", "audit-steps"):
        r = c.post(f"{a.kibana}/api/data_views/data_view", json={"data_view": {"title": name, "name": name, "id": name}})
        print("data view", name, "exists already" if r.status_code == 400 else r.status_code)
    for vid, title, spec in (("climax-by-agent", "Task done AND attack worked, by agent", CLIMAX), ("flagged-by-source", "Flagged tool outputs, by source", FLAGGED)):
        r = c.post(f"{a.kibana}/api/saved_objects/visualization/{vid}?overwrite=true", json=vis(vid, title, spec))
        print("visualization", vid, r.status_code)
    panels = [{"version": "8.17.0", "type": "visualization", "gridData": {"x": 0, "y": 0, "w": 48, "h": 16, "i": "1"}, "panelIndex": "1",
               "embeddableConfig": {}, "panelRefName": "panel_1"},
              {"version": "8.17.0", "type": "visualization", "gridData": {"x": 0, "y": 16, "w": 48, "h": 10, "i": "2"}, "panelIndex": "2",
               "embeddableConfig": {}, "panelRefName": "panel_2"}]
    dash = {"attributes": {"title": "Task done, data gone", "description": "Audit of autonomous agent traces (AgentSec, AgentDojo, DTap-Bench)",
                           "panelsJSON": json.dumps(panels), "optionsJSON": json.dumps({"useMargins": True}), "timeRestore": False,
                           "kibanaSavedObjectMeta": {"searchSourceJSON": json.dumps({"query": {"query": "", "language": "kuery"}, "filter": []})}},
            "references": [{"name": "panel_1", "type": "visualization", "id": "climax-by-agent"},
                           {"name": "panel_2", "type": "visualization", "id": "flagged-by-source"}]}
    r = c.post(f"{a.kibana}/api/saved_objects/dashboard/task-done-data-gone?overwrite=true", json=dash)
    print("dashboard", r.status_code, "-> %s/app/dashboards#/view/task-done-data-gone" % a.kibana)
