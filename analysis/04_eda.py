"""EDA over every converted source. Writes results/eda/*.csv, summary.json and figures."""
import json

import pandas as pd

from auditlab import eda
from auditlab.paths import DATA_PROCESSED, FIGURES, RESULTS

out = RESULTS / "eda"
out.mkdir(exist_ok=True)


def load_sessions() -> pd.DataFrame:
    parts = [pd.read_parquet(p) for p in sorted(DATA_PROCESSED.glob("*_sessions.parquet"))]
    return pd.concat(parts, ignore_index=True)


def load_tool_steps(source: str) -> pd.DataFrame:
    path = DATA_PROCESSED / f"{source}_steps.parquet"
    if not path.exists():
        path = DATA_PROCESSED / f"{source}_steps"
    if not path.exists():
        return pd.DataFrame(columns=["role", "tool_name", "status"])
    return pd.read_parquet(path, columns=["role", "tool_name", "status"])


def save_fig(fig, name):
    fig.write_html(FIGURES / f"{name}.html", include_plotlyjs="cdn")
    fig.write_image(FIGURES / f"{name}.png", width=1600, height=900, scale=1)


sessions = load_sessions()
# one label per agent setup: DTap runs the same model under several frameworks
sessions["agent"] = sessions["model"].where(~sessions["defence"].fillna("").str.startswith("framework:"),
                                            sessions["model"] + " · " + sessions["defence"].str.removeprefix("framework:"))
summary = {"overview": eda.overview(sessions).to_dict("records"),
           "missing_share": {s: eda.missing_share(g).to_dict() for s, g in sessions.groupby("source")},
           "trace_length": eda.trace_length(sessions).to_dict("records"),
           "method": "attack rates = attack_success / non-crashed attack runs, Wilson 95% CI; outliers = n_steps > Q3+3*IQR"}
eda.overview(sessions).to_csv(out / "overview.csv", index=False)

cuts = {"agentdojo": [["model"], ["defence"], ["attack_type"], ["domain"]],
        "dtap": [["agent"], ["risk_category"], ["injection_vector"], ["domain"]]}
for src, groups in cuts.items():
    s = sessions[sessions.source == src]
    if s.empty:
        continue
    for by in groups:
        data, scope = s, ""
        if src == "agentdojo":
            # Fair comparisons: every model and every defence was run with the important_instructions attack, but only
            # gpt-4o (no defence) was run with every attack type.
            if by[0] in ("model", "defence", "domain"):
                data = s[s.attack_type == "important_instructions"]
                if by[0] == "defence":
                    data = data[data.model == "gpt-4o-2024-05-13"]
                scope = "AgentDojo, attack = important_instructions" + (", model = gpt-4o" if by[0] == "defence" else "")
            elif by[0] == "attack_type":
                data = s[(s.model == "gpt-4o-2024-05-13") & (s.defence == "none")]
                scope = "AgentDojo, model = gpt-4o, no defence"
        if src == "dtap" and by[0] in ("agent", "domain", "risk_category"):
            data, scope = s[s.injection_vector == "indirect"], "DTap, indirect injections only"
        t = eda.attack_success_by(data, by)
        name = f"{src}_attack_by_{by[0]}"
        t.to_csv(out / f"{name}.csv", index=False)
        save_fig(eda.figure_attack_rate(t.head(25), by=by[0], scope=scope), f"eda_{name}")
    tu = eda.tool_usage(load_tool_steps(src))
    tu.to_csv(out / f"{src}_tool_usage.csv", index=False)
    st = load_tool_steps(src)
    tool = st[st.role == "tool"]
    known = tool[tool.status.notna()]
    summary[f"{src}_tool_error_rate"] = float((known.status == "error").mean()) if len(known) else None
    summary[f"{src}_tool_status_missing_share"] = float(tool.status.isna().mean()) if len(tool) else None

save_fig(eda.figure_trace_length(sessions[sessions.source != "agentsec"]), "eda_trace_length")
(out / "summary.json").write_text(json.dumps(summary, indent=2, default=str))
print(json.dumps(summary["overview"], indent=1, default=str))
