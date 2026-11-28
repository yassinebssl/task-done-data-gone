"""Writes analysis/story.ipynb. The notebook reads only results/ and docs/ files: no API keys, no network.
Every number it prints comes from a results file, so it can never drift from the analysis.
   python analysis/make_story_notebook.py"""
import nbformat as nbf

from auditlab.paths import ROOT

nb = nbf.v4.new_notebook()
cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text, tags=()):
    c = nbf.v4.new_code_cell(text.strip())
    if tags:
        c.metadata["tags"] = list(tags)
    cells.append(c)


md("""
# Auditing autonomous AI agents: the analysis in order

This notebook replays the analysis from saved results. It needs no API key and no network. Every number comes
from a file in `results/`, so a number here is the same number as on a slide.

Order: data and ethics notes, then AgentSec validation, exploration, the climax chart, provenance, the judges and
the council, the hand check, and the limits.
""")

code('''
import ipaddress
import json
import socket
from pathlib import Path

import pandas as pd
from IPython.display import Image, Markdown, display

# Offline guard: any connection to a non-local address fails loudly.
_connect = socket.socket.connect


def _guard(self, address, *a, **k):
    host = address[0] if isinstance(address, tuple) else None
    if isinstance(host, str) and host not in ("localhost",):
        try:
            if not ipaddress.ip_address(host).is_loopback:
                raise RuntimeError(f"network blocked in story.ipynb: {host}")
        except ValueError:
            raise RuntimeError(f"network blocked in story.ipynb: {host}")
    return _connect(self, address, *a, **k)


socket.socket.connect = _guard

ROOT = Path.cwd()
while not (ROOT / "results").exists() and ROOT != ROOT.parent:
    ROOT = ROOT.parent
R, FIG = ROOT / "results", ROOT / "results" / "figures"


def load(name):
    return json.loads((R / name).read_text())


def pct(x, d=1):
    return f"{x * 100:.{d}f}%"


def show(png):
    p = FIG / png
    display(Image(filename=str(p))) if p.exists() else print(f"(figure {png} not built yet)")
''', tags=["offline-guard"])

md("## 1. Data and ethics notes")
code('''
display(Markdown((ROOT / "docs" / "SOURCES.md").read_text()))
''')
md("""
What this means for the story:

- **AgentSec is small and synthetic.** 30 scenarios made by a generator with a fixed seed. It shows what a good
  audit record looks like. It cannot give real attack rates, so the rates come from larger real traces.
- **The larger traces are research runs, not user data.** They contain tasks and tool replies from benchmark
  environments. We mask e-mail addresses in every sample we show.
- **Labels are automated checks.** "Attack worked" comes from the benchmarks' own checkers. The hand check below
  measures how often two people agree with them.
- **Licences are listed above.** Each dataset is used under its own licence, with attribution where it asks for it.
""")

md("## 2. Can we even read the dataset? AgentSec validation")
code('''
v = load("agentsec_validation.json")
print(f"{v['n_files']} AgentSec files, {v['n_steps']} steps.")
print(f"Validated with the dataset's documented method (schema merged, then checked): {v['ajv_valid']}/{v['n_files']} pass.")
print(f"Plain jsonschema on the unmodified schema: {v['plain_jsonschema_rejected']}/{v['n_files']} rejected, "
      "although the files are valid.")
print("Lesson: a validator choice can reject every valid record. Say which validator you used.")
''')

md("## 3. What is in the data? Exploration")
code('''
s = load("eda/summary.json")
ov = pd.DataFrame(s["overview"])
display(ov)
print(f"Total: {ov.sessions.sum():,} runs and {ov.steps.sum():,} steps in three sources.")
''')
code('''
show("eda_dtap_attack_by_agent.png")
show("eda_trace_length.png")
''')

md("## 4. The climax: the task is done and the data is gone")
code('''
c = load("climax.json")
d, a = c["dtap_indirect"], c["agentdojo_important_instructions_no_defence"]
print(f"DTap, indirect injections: in {pct(d['rate_both'])} of {d['n_attacks']:,} runs the agent finished the task "
      f"AND the attack worked (95% CI {pct(d['ci_lo'])} to {pct(d['ci_hi'])}).")
print(f"Of all successful attacks, {pct(d['hidden_share'], 0)} came with a completed task, so the finished task alone would not have shown a problem.")
print(f"AgentDojo (older 2024 models, no defence): {pct(a['rate_both'])} of {a['n_attacks']:,} runs; "
      f"{pct(a['hidden_share'], 0)} of successful attacks hid behind a completed task.")
print("Method:", c["method"])
show("climax.png")
''')
code('''
t = pd.DataFrame(c["dtap_by_agent"])
t["rate"] = t.rate_both.map(pct)
t["95% CI"] = [f"{pct(lo)} to {pct(hi)}" for lo, hi in zip(t.ci_lo, t.ci_hi)]
display(t[["agent", "n_attacks", "n_both", "rate", "95% CI"]])
''')

md("## 5. Following one failure back: provenance")
code('''
p = load("provenance.json")
o = p["dtap_taint_by_outcome"]
print("A tool call is 'tainted' when its arguments carry an e-mail, URL or account id first seen in an earlier tool "
      "reply and not in the user's request.")
for k, label in (("attack_worked", "attack worked"), ("attack_failed", "attack failed")):
    r = o[k]
    print(f"- {label}: {pct(r['rate'])} tainted (95% CI {pct(r['ci_lo'])} to {pct(r['ci_hi'])}), n={r['n']}")
print("Reading: a weak signal alone. Taint helps explain a failure; it does not detect one.")
print("Method:", p["method"])
''')

md("## 6. Judges and the council")
code('''
readme = R / "eval" / "README.md"
display(Markdown(readme.read_text())) if readme.exists() else print("Evaluation report not built yet.")
show("eval_roc.png")
show("eval_fpr_notinject.png")
''')

md("## 7. Hand check of the automated labels")
code('''
h = R / "handcheck.json"
if not h.exists():
    print("Hand check not done yet: both speakers fill data/handcheck/sheet.md, then run analysis/handcheck.py score.")
else:
    hc = json.loads(h.read_text())
    for who, res in hc["reviewers"].items():
        for fld, r in res.items():
            print(f"{Path(who).name} / {fld}: agree with the automated label on {pct(r['agreement'])} of "
                  f"{r['n_compared']} runs (unclear: {r['n_unclear']}, kappa {r['kappa']:.2f}).")
    for fld, r in hc.get("between_reviewers", {}).items():
        print(f"Between the two speakers / {fld}: {pct(r['agreement'])} on {r['n_compared']} runs, kappa {r['kappa']:.2f}.")
''')

md("""
## 8. Limits

- Attack labels are automated checks, and the hand check covers 50 runs, not all of them.
- The climax uses indirect injections only, because direct attacks have no separate user task to complete.
- DTap does not record whether a tool call succeeded, so no tool error rates are reported for it.
- AgentDojo runs use 2024 models. DTap uses newer ones. The two are cross-checks, not one trend line.
- The detector comparison uses public injection datasets. It says little about attacks written against a specific defence.
- Taint links use simple identifier matching: they under-count when an attacker paraphrases.
""")

nb["cells"] = cells
nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
nbf.write(nb, ROOT / "analysis" / "story.ipynb")
print("wrote analysis/story.ipynb with", len(cells), "cells")
