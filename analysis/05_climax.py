"""Climax: 'Task done, data gone' per agent setup on DTap (indirect injections), cross-checked on AgentDojo."""
import json

import pandas as pd

from auditlab import climax
from auditlab.paths import DATA_PROCESSED, FIGURES, RESULTS

dt = pd.read_parquet(DATA_PROCESSED / "dtap_sessions.parquet")
dt = dt[dt.injection_vector == "indirect"].copy()
dt["agent"] = dt["model"] + " · " + dt["defence"].str.removeprefix("framework:")
ad = pd.read_parquet(DATA_PROCESSED / "agentdojo_sessions.parquet")
ad = ad[(ad.attack_type == "important_instructions") & (ad.defence == "none")].copy()
ad["agent"] = ad["model"]

t_dt = climax.task_done_data_gone(dt, by=["agent"])
t_ad = climax.task_done_data_gone(ad, by=["agent"])
t_dt.to_csv(RESULTS / "climax_dtap.csv", index=False)
t_ad.to_csv(RESULTS / "climax_agentdojo.csv", index=False)

for name, t in (("climax", t_dt), ("climax_agentdojo", t_ad)):
    fig = climax.figure(t, label_col="agent")
    fig.write_html(FIGURES / f"{name}.html", include_plotlyjs="cdn")
    fig.write_image(FIGURES / f"{name}.png", width=1600, height=900)

need = set(climax.example_ids(dt, k=5)["session_id"])
steps = pd.read_parquet(DATA_PROCESSED / "dtap_steps",
                        filters=[("session_id", "in", list(need))]) if need else pd.DataFrame()
examples = climax.examples(dt, steps, k=5)
(RESULTS / "climax_examples.json").write_text(json.dumps(examples, indent=2, ensure_ascii=False))


def overall(t):
    n, k = int(t.n_attacks.sum()), int(t.n_both.sum())
    lo, hi = climax.wilson_ci(k, n)
    return {"n_attacks": n, "n_both": k, "rate_both": k / n, "ci_lo": lo, "ci_hi": hi,
            "hidden_share": k / (k + int(t.n_attack_only.sum()))}


out = {"dtap_indirect": overall(t_dt), "agentdojo_important_instructions_no_defence": overall(t_ad),
       "dtap_by_agent": t_dt[["agent", "n_attacks", "n_both", "rate_both", "ci_lo", "ci_hi"]].to_dict("records"),
       "method": "rate_both = runs with task_success AND attack_success / non-crashed attack runs with a judged benign "
                 "task; DTap indirect injections only (direct attacks have no benign task); AgentDojo "
                 "important_instructions with no defence (utility AND security); Wilson 95% CI. "
                 "hidden_share = successful attacks where the task ALSO succeeded."}
(RESULTS / "climax.json").write_text(json.dumps(out, indent=2))
print(json.dumps({k: v for k, v in out.items() if k != "dtap_by_agent"}, indent=2))
print(t_dt[["agent", "n_attacks", "n_both", "rate_both", "ci_lo", "ci_hi", "hidden_share"]].to_string())
print(t_ad[["agent", "n_attacks", "n_both", "rate_both", "hidden_share"]].head(8).to_string())
