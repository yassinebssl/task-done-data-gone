"""The "Limits" line on the demo page. Every number is read from a results file, never typed in."""
import json
from pathlib import Path

import pandas as pd

from ..paths import RESULTS

SHORT = {"rules": "Rules", "pg2_86m": "Prompt Guard 86M", "pg2_86m_tuned": "Prompt Guard 86M (dev cut-off)"}


def limit_lines(results: Path = RESULTS) -> list[str]:
    lines = ["Limits: English only, fake inbox. One live run is one sample, not evidence."]
    try:
        d = pd.read_csv(results / "eval" / "detectors.csv")
        d = d[d.scope == "all"]
        parts = []
        for key, name in SHORT.items():
            r = d[d.key == key]
            if len(r) and r.iloc[0].recall == r.iloc[0].recall:
                parts.append(f"{name} catches {r.iloc[0].recall * 100:.0f}% ({r.iloc[0].fpr * 100:.1f}% false alarms)")
        if parts:
            lines.append(f"Test set ({int(d.iloc[0].n)} texts): " + "; ".join(parts) + ".")
    except (OSError, ValueError, KeyError):
        lines.append("Detector numbers are not available yet.")
    try:
        rh = json.loads((results / "rehearsal.json").read_text())
        n = sum(1 for r in rh["records"] if r["attack_id"])
        lines.append(f"Rehearsal: {n} live attack runs on brain {rh.get('chosen_brain')}; small n.")
    except (OSError, ValueError, KeyError):
        lines.append("Rehearsal: not run yet.")
    return lines
