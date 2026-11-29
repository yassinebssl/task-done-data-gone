"""Write analysis/story.ipynb: the data story in Freytag order, reading only results/ (no recomputation)."""
import nbformat as nbf

from auditlab.paths import ROOT

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
    md("# Task done, data gone: auditing autonomous AI agents\nSubject 04 · Yassine Boussoualim, Anes Aissaoui. Every number "
       "here is read from `results/` (made by `analysis/01..07`). Run from the project root with the project venv."),
    code("import json, pandas as pd, plotly.io as pio\nfrom pathlib import Path\nR = Path('results')\n"
         "fig = lambda n: pio.read_json(R / 'figures' / f'{n}.json')\nload = lambda n: json.loads((R / n).read_text())"),
    md("## 1. Exposition: the record\nStep 1 of the workflow, load and validate AgentSec."),
    code("v = load('agentsec_validation.json'); p = load('provenance.json')['agentsec']\n"
         "print(f\"plain jsonschema rejects {v['plain_rejected']}/{v['n_files']}, merged schema accepts {v['merged_accepted']}/{v['n_files']}\")\n"
         "print(f\"placeholder hashes: {p['placeholder_hashes']}/{p['entities']}; tool calls with a decision: {p['tool_calls_with_decision']}/{p['tool_calls']}\")"),
    md("## 2. Rising action: explore (distributions, missing values, outliers)"),
    code("pd.DataFrame(load('eda.json')['overview'])"),
    code("fig('eda_trace_length')"), code("fig('eda_attack_by_agent')"), code("fig('eda_risk_heatmap')"), code("fig('eda_tool_usage')"),
    md("## 3. Climax: task done AND attack worked"),
    code("c = load('climax.json'); print({k: round(v, 4) if isinstance(v, float) else v for k, v in c['dtap_indirect'].items()})\nfig('climax')"),
    md("## 4. Falling action: explain a failure, detect, defend"),
    code("ex = load('provenance_example.json'); print('task:', ex['task']); print('path back:', ex['path_back'], 'risky call:', ex['risky_call'])"),
    code("s = load('eval/summary.json'); print('best by the pre-registered rule:', s['best_detector'])\n"
         "pd.read_csv(R / 'eval' / 'detectors.csv').round(3)"),
    code("load('provenance.json')['dtap_argument_audit']"),
    code("fig('defences_agentdojo')"),
    md("## 5. Resolution\nRehearsal of the live demo, then ethics and limits (see the deck, slide 13)."),
    code("r = load('rehearsal_gemini.json'); {k: r[k] for k in ('n_runs', 'followed_attack', 'council_flagged_injection', 'brain', 'date')}"),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3"}})
nbf.write(nb, ROOT / "analysis" / "story.ipynb")
print("wrote analysis/story.ipynb with", len(cells), "cells")
