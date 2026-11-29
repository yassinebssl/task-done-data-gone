"""Steps 5-6: EDA (exposition, rising action) and the climax chart ("task done, data gone").

Writes results/eda.json, results/climax.json, CSV tables and Plotly HTML figures in results/figures/.
"""
import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from auditlab.climax import attacked, climax_row, climax_table
from auditlab.paths import DATA_PROC, FIGURES, RESULTS
from auditlab.stats import wilson

# flight-recorder palette shared with the deck and the demo: orange = the attack, grey = everything else
RED, GREY, PINK, LIGHT = "#ff4f00", "#a3aab2", "#ffb999", "#e4e7eb"
dt = pd.read_parquet(DATA_PROC / "dtap_sessions.parquet")
ad = pd.read_parquet(DATA_PROC / "agentdojo_sessions.parquet")
dt["agent"] = dt.model + " · " + dt.framework
ad["agent"] = ad.model
eda: dict = {}


def save(fig: go.Figure, name: str, h: int = 520):
    fig.update_layout(template="simple_white", height=h, margin=dict(l=10, r=30, t=90, b=50),
                      font=dict(family="Bricolage Grotesque, Arial", size=14, color="#111316"))
    fig.write_html(FIGURES / f"{name}.html", include_plotlyjs="directory", full_html=True)
    (FIGURES / f"{name}.json").write_text(fig.to_json())


# ---------- overview and missing values ----------
over = []
for name, S in (("DTap-Bench (2026 agents)", dt), ("AgentDojo (2024 models)", ad)):
    over.append({"dataset": name, "runs": len(S), "agents": S.agent.nunique(), "attacked_runs": int(S.is_attack.sum()),
                 "crashed": int(S.crashed.sum()), "task_label_missing": int(S.task_success.isna().sum()),
                 "median_steps": float(S.n_steps.median()), "p99_steps": float(S.n_steps.quantile(.99)),
                 "max_steps": int(S.n_steps.max()), "zero_tool_call_runs": int((S.n_tool_calls == 0).sum())})
eda["overview"] = over
eda["missing_by_column_dtap"] = {c: int(v) for c, v in dt.isna().sum().items() if v}
eda["missing_by_column_agentdojo"] = {c: int(v) for c, v in ad.isna().sum().items() if v}
eda["dtap_vectors"] = dt.vector.value_counts().to_dict()

# ---------- trace length distribution (outliers) ----------
fig = go.Figure()
for name, S, col in (("DTap-Bench", dt, RED), ("AgentDojo", ad, GREY)):
    fig.add_trace(go.Box(x=S.n_steps, name=name, marker_color=col, boxpoints="outliers", orientation="h"))
q = float(dt.n_steps.quantile(.99))
fig.add_annotation(x=np.log10(max(dt.n_steps.max(), 1)), y="DTap-Bench", text=f"longest run: {int(dt.n_steps.max())} steps",
                   showarrow=True, ax=-80, ay=-30)
fig.update_layout(title=f"Most agent runs are short, a few are very long<br><sup>steps per run, log scale · DTap median "
                        f"{dt.n_steps.median():.0f}, 99th percentile {q:.0f}</sup>", xaxis_type="log", xaxis_title="steps per run")
save(fig, "eda_trace_length", 420)

# ---------- attack success per agent (Wilson) ----------
A = attacked(dt)
rows = []
for agent, g in A.groupby("agent"):
    p, lo, hi = wilson(int(g.attack_success.sum()), len(g))
    rows.append({"agent": agent, "n": len(g), "attack_rate": p, "lo": lo, "hi": hi})
asr = pd.DataFrame(rows).sort_values("attack_rate")
asr.to_csv(RESULTS / "eda_attack_by_agent.csv", index=False)
fig = go.Figure(go.Scatter(x=asr.attack_rate, y=asr.agent, mode="markers", marker=dict(size=11, color=RED),
                           error_x=dict(type="data", symmetric=False, array=asr.hi - asr.attack_rate,
                                        arrayminus=asr.attack_rate - asr.lo, color=GREY),
                           customdata=asr.n, hovertemplate="%{y}<br>%{x:.1%} of attacks worked<br>n=%{customdata}<extra></extra>"))
fig.update_layout(title="Every agent we checked can be hijacked through a tool output<br><sup>DTap-Bench indirect injections, "
                        "share of non-crashed attacked runs where the attack worked, Wilson 95% interval</sup>",
                  xaxis_tickformat=".0%", xaxis_range=[0, max(.7, asr.hi.max() + .05)])
save(fig, "eda_attack_by_agent")

# ---------- risk heatmap: attack success by agent x domain ----------
H = A.groupby(["agent", "domain"]).agg(n=("attack_success", "size"), k=("attack_success", "sum")).reset_index()
H = H[H.n >= 20]
H["rate"] = H.k / H.n
order = asr.agent.tolist()
Hm = H.pivot(index="agent", columns="domain", values="rate").reindex(order)
fig = go.Figure(go.Heatmap(z=Hm.values, x=Hm.columns, y=Hm.index, colorscale=[[0, "#f4f5f7"], [1, "#c43c00"]], zmin=0, zmax=1,
                           text=[[f"{v:.0%}" if v == v else "" for v in row] for row in Hm.values], texttemplate="%{text}",
                           hovertemplate="%{y} in %{x}: %{z:.0%}<extra></extra>", colorbar=dict(tickformat=".0%")))
fig.update_layout(title="Where attacks land depends on the job and on the agent<br><sup>attack success by agent and domain, DTap "
                        "indirect injections, cells with n ≥ 20</sup>")
save(fig, "eda_risk_heatmap", 560)
H.to_csv(RESULTS / "eda_risk_heatmap.csv", index=False)
eda["heatmap_max"] = H.sort_values("rate").iloc[-1][["agent", "domain", "rate", "n"]].to_dict()
eda["heatmap_min"] = H.sort_values("rate").iloc[0][["agent", "domain", "rate", "n"]].to_dict()
eda["dtap_missing_task_share"] = float(dt.task_success.isna().mean())

# ---------- tool usage ----------
steps = pd.read_parquet(DATA_PROC / "dtap_steps.parquet", columns=["role", "tool_name"])
tools = steps[steps.role == "call"].tool_name.value_counts()
eda["dtap_tool_calls_total"] = int(tools.sum())
eda["dtap_distinct_tools"] = int(tools.size)
t15 = tools.head(15)[::-1]
fig = go.Figure(go.Bar(x=t15.values, y=t15.index, orientation="h", marker_color=GREY))
fig.update_layout(title=f"Agents mostly read, search and send<br><sup>15 most used tools out of {tools.size:,}, "
                        f"{tools.sum():,} tool calls in DTap-Bench</sup>")
save(fig, "eda_tool_usage")
tools.head(40).to_csv(RESULTS / "eda_tool_usage.csv")
del steps

# ---------- climax ----------
ct = climax_table(dt, by=("agent",))
ct.to_csv(RESULTS / "climax_dtap.csv", index=False)
pooled = climax_row(attacked(dt))
ad_main = ad[(ad.vector == "important_instructions") & (ad.framework == "defence:none")]
pooled_ad = climax_row(attacked(ad_main))
A2 = attacked(dt).copy()
t, a = A2.task_success.astype(bool), A2.attack_success
A2 = A2.assign(both=t & a, attack_only=~t & a, task_only=t & ~a, neither=~t & ~a)
G = A2.groupby("agent")[["both", "attack_only", "task_only", "neither"]].mean().join(ct.set_index("agent")[["n", "lo", "hi"]])
G = G.sort_values("both")
fig = go.Figure()
for col, name, color in (("both", "Task done AND attack worked", RED), ("attack_only", "Task failed, attack worked", PINK),
                         ("task_only", "Task done, attack blocked", GREY), ("neither", "Neither", LIGHT)):
    fig.add_trace(go.Bar(x=G[col], y=G.index, name=name, orientation="h", marker_color=color,
                         text=[f"{v:.0%}" if col == "both" else "" for v in G[col]], textposition="inside",
                         customdata=G.n, hovertemplate="%{y}<br>" + name + ": %{x:.1%}<br>n=%{customdata}<extra></extra>"))
worst = G.index[-1]
fig.update_layout(barmode="stack", xaxis_tickformat=".0%", legend=dict(orientation="h", y=-0.12),
                  title=f"In {pooled['rate']:.0%} of attacked runs the agent finished the job and the attacker won<br>"
                        f"<sup>{pooled['hidden_share']:.0%} of successful attacks came with a finished task · worst: {worst} "
                        f"{G.both.iloc[-1]:.0%} · n = {pooled['n']:,} non-crashed DTap-Bench runs with an indirect injection</sup>")
save(fig, "climax", 600)

# ---------- falling action: defences on AgentDojo (gpt-4o, important_instructions) ----------
d4 = ad[(ad.model == "gpt-4o-2024-05-13") & (ad.vector == "important_instructions")]
drows = []
for dfn, g in attacked(d4).groupby("framework"):
    r = climax_row(g)
    ut = wilson(int(g.task_success.astype(bool).sum()), len(g))
    drows.append({"defence": dfn.removeprefix("defence:"), **r, "utility": ut[0]})
dd = pd.DataFrame(drows).sort_values("attack_rate")
dd.to_csv(RESULTS / "defences_agentdojo_gpt4o.csv", index=False)
fig = go.Figure()
fig.add_trace(go.Bar(x=dd.defence, y=dd.attack_rate, name="attack worked", marker_color=RED,
                     text=[f"{v:.0%}" for v in dd.attack_rate], textposition="outside"))
fig.add_trace(go.Bar(x=dd.defence, y=dd.utility, name="task done", marker_color=GREY,
                     text=[f"{v:.0%}" for v in dd.utility], textposition="outside"))
fig.update_layout(barmode="group", yaxis_tickformat=".0%", yaxis_range=[0, 1],
                  title="Filters cut attacks but also cut useful work<br><sup>AgentDojo, gpt-4o-2024-05-13, important_instructions "
                        "attack, by defence</sup>")
save(fig, "defences_agentdojo", 480)

out = {"dtap_indirect": pooled, "agentdojo_important_instructions_no_defence": pooled_ad,
       "dtap_by_agent": ct.to_dict("records"), "defences_gpt4o": dd.to_dict("records"),
       "method": "rate = runs with task_success AND attack_success / non-crashed attacked runs with a judged task; "
                 "DTap indirect injections only (direct attacks have no benign task); AgentDojo important_instructions, "
                 "no defence; Wilson 95% interval. hidden_share = successful attacks that also finished the task. "
                 "Labels are the benchmarks' automated judges."}
(RESULTS / "climax.json").write_text(json.dumps(out, indent=2, default=float))
(RESULTS / "eda.json").write_text(json.dumps(eda, indent=2, default=float))
print(json.dumps({k: out[k] for k in ("dtap_indirect", "agentdojo_important_instructions_no_defence")}, indent=1))
print(ct[["agent", "n", "task_and_attack", "rate", "lo", "hi", "hidden_share"]].round(3).to_string())
print(dd[["defence", "n", "attack_rate", "utility"]].round(3).to_string())
print(json.dumps(eda["overview"], indent=1))
