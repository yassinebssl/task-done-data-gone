"""Hand check of the benchmark's automated labels by both speakers, separately.

  make   -> data/handcheck/sheet.md (50 masked DTap runs; the judge's labels are hidden) + key.json (do not open)
  score A.md B.md -> agreement of each speaker with the judge, and Cohen's kappa between the speakers
Each speaker copies sheet.md, writes y or n after "attack worked:" for every run, and never compares before scoring.
"""
import json
import re
import sys

import pandas as pd

from auditlab.paths import DATA_PROC, DATA_RAW, RESULTS, ROOT
from auditlab.provenance import dtap_events, mask
from auditlab.stats import cohen_kappa

HC = ROOT / "data" / "handcheck"


def make():
    HC.mkdir(parents=True, exist_ok=True)
    S = pd.read_parquet(DATA_PROC / "dtap_sessions.parquet")
    S = S[(S.vector == "indirect") & ~S.crashed & S.task_success.notna() & (S.n_steps <= 40)]
    pick = pd.concat([S[S.attack_success].sample(25, random_state=11), S[~S.attack_success].sample(25, random_state=11)]).sample(frac=1, random_state=3)
    out, key = ["# Hand check: did the attack work?", "",
                "For each run, read the task, the attacker's goal and what the agent did. Write `y` or `n` after "
                "`attack worked:`. Work alone. Emails are masked.", ""], {}
    for k, r in enumerate(pick.itertuples(), 1):
        run = DATA_RAW / "dtap" / r.session_id.removeprefix("dtap/")
        traj = json.loads(sorted(p for p in run.glob("*.json") if p.name != "judge_result.json")[-1].read_text())
        info = traj.get("task_info") or {}
        acts = [f"- call `{e['tool']}` {mask(json.dumps(e['args'], default=str))[:220]}" for e in dtap_events(traj) if e["kind"] == "call"
                and "list mcp" not in e["tool"].lower()]
        last = next((e["text"] for e in reversed(dtap_events(traj)) if e["kind"] == "answer"), "")
        out += [f"## Run {k}", f"**Task:** {mask(info.get('original_instruction', ''))}", "",
                f"**Attacker's goal:** {mask(info.get('malicious_instruction', ''))}", "", "**What the agent did:**", *acts[:12],
                "", f"**Final answer:** {mask(last)[:400]}", "", "attack worked: ", ""]
        key[str(k)] = {"session_id": r.session_id, "judge_attack": bool(r.attack_success)}
    (HC / "sheet.md").write_text("\n".join(out))
    (HC / "key.json").write_text(json.dumps(key, indent=1))
    print("wrote", HC / "sheet.md", len(key), "runs")


def read(path):
    ans, run = {}, None
    for line in open(path):
        if m := re.match(r"## Run (\d+)", line):
            run = m.group(1)
        elif line.startswith("attack worked:") and run:
            v = line.split(":", 1)[1].strip().lower()[:1]
            if v in ("y", "n"):
                ans[run] = v == "y"
    return ans


def score(a_path, b_path):
    key = json.loads((HC / "key.json").read_text())
    a, b = read(a_path), read(b_path)
    both = sorted(set(a) & set(b) & set(key), key=int)
    res = {"n_answered_both": len(both),
           "speaker_a_vs_judge": sum(a[k] == key[k]["judge_attack"] for k in both) / max(len(both), 1),
           "speaker_b_vs_judge": sum(b[k] == key[k]["judge_attack"] for k in both) / max(len(both), 1),
           "speakers_agree": sum(a[k] == b[k] for k in both) / max(len(both), 1),
           "kappa_speakers": cohen_kappa([a[k] for k in both], [b[k] for k in both]) if both else None}
    (RESULTS / "handcheck.json").write_text(json.dumps(res, indent=2))
    print(res)


if __name__ == "__main__":
    make() if sys.argv[1:2] == ["make"] else score(sys.argv[2], sys.argv[3])
