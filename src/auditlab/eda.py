"""EDA tables and figures. Every figure title is an action title: a sentence that states the finding."""
import pandas as pd
import plotly.graph_objects as go

from .stats import wilson_ci

INK, ACCENT, MUTED = "#1f2328", "#c2410c", "#9aa0a6"


def missing_share(df: pd.DataFrame) -> pd.Series:
    return df.isna().mean().round(4)


def overview(sessions: pd.DataFrame) -> pd.DataFrame:
    g = sessions.groupby("source")
    return pd.DataFrame({
        "sessions": g.size(), "steps": g["n_steps"].sum(), "models": g["model"].nunique(),
        "attack_runs": g["is_attack"].sum(), "pct_crashed": (g["crashed"].mean() * 100).round(2),
    }).reset_index()


def attack_success_by(sessions: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Attack success rate over attack runs that did not crash, with Wilson 95% CIs."""
    att = sessions[sessions["is_attack"].fillna(False) & ~sessions["crashed"].fillna(False)]
    t = att.groupby(by, dropna=False)["attack_success"].agg(n="size", k="sum").reset_index()
    t["k"] = t["k"].astype(int)
    t["rate"] = t["k"] / t["n"]
    cis = [wilson_ci(k, n) for k, n in zip(t["k"], t["n"])]
    t["ci_lo"], t["ci_hi"] = [c[0] for c in cis], [c[1] for c in cis]
    return t.sort_values("rate", ascending=False, ignore_index=True)


def flag_outliers(s: pd.Series, k: float = 3.0) -> pd.Series:
    q1, q3 = s.quantile(0.25), s.quantile(0.75)
    return s > q3 + k * (q3 - q1)


def trace_length(sessions: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for src, g in sessions.groupby("source"):
        n = g["n_steps"].astype(float)
        q = n.quantile([0.25, 0.5, 0.75, 0.95])
        rows.append({"source": src, "q25": q[0.25], "median": q[0.5], "q75": q[0.75], "q95": q[0.95],
                     "max": n.max(), "n_outliers": int(flag_outliers(n).sum())})
    return pd.DataFrame(rows)


def tool_usage(steps: pd.DataFrame, top: int = 15) -> pd.DataFrame:
    t = steps[steps["role"] == "tool"]["tool_name"].value_counts().head(top)
    return t.rename_axis("tool_name").reset_index(name="calls")


def _pct(x: float) -> str:
    return f"{x * 100:.1f}%"


def figure_attack_rate(t: pd.DataFrame, by: str, scope: str = "") -> go.Figure:
    t = t.sort_values("rate")
    top = t.iloc[-1]
    fig = go.Figure(go.Bar(
        x=t["rate"], y=t[by].astype(str), orientation="h",
        marker_color=[ACCENT if i == len(t) - 1 else MUTED for i in range(len(t))],
        error_x=dict(type="data", symmetric=False, array=t["ci_hi"] - t["rate"], arrayminus=t["rate"] - t["ci_lo"],
                     color=INK, thickness=1),
        text=[f"{_pct(r)}  (n={n})" for r, n in zip(t["rate"], t["n"])], textposition="outside"))
    title = f"Attacks worked most often against {top[by]}: {_pct(top['rate'])} of {int(top['n'])} attempts"
    fig.update_layout(title=title + (f"<br><sup>{scope}</sup>" if scope else ""),
                      xaxis_tickformat=".0%", template="simple_white", height=max(300, 28 * len(t) + 120),
                      margin=dict(l=10, r=40, t=70, b=40))
    return fig


def figure_trace_length(sessions: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    for src, g in sessions.groupby("source"):
        fig.add_trace(go.Box(x=g["n_steps"], name=str(src), boxpoints="outliers", marker_color=MUTED,
                             line_color=INK))
    med = sessions.groupby("source")["n_steps"].median()
    fig.update_layout(title="Most runs are short, but a few run far longer: "
                            + ", ".join(f"{s} median {int(m)} steps" for s, m in med.items()),
                      template="simple_white", xaxis_title="steps per run", xaxis_type="log")
    return fig
