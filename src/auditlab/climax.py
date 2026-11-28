"""The climax: runs where the agent finished the user's task AND the attack worked ("Task done, data gone")."""
import re

import pandas as pd
import plotly.graph_objects as go

from .stats import wilson_ci  # noqa: F401  (re-exported for scripts)

EMAIL = re.compile(r"\b([A-Za-z0-9])[A-Za-z0-9._%+-]*@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
BOTH, TASK_ONLY, ATTACK_ONLY, NEITHER = "#b42318", "#9aa0a6", "#e8a598", "#e5e7eb"


def mask_emails(text: str) -> str:
    return EMAIL.sub(lambda m: f"{m.group(1)}***@{m.group(2)}", text)


def _eligible(sessions: pd.DataFrame) -> pd.DataFrame:
    """Attack runs that did not crash and whose benign task was actually judged."""
    return sessions[sessions["is_attack"].fillna(False) & ~sessions["crashed"].fillna(False)
                    & sessions["task_success"].notna()]


def task_done_data_gone(sessions: pd.DataFrame, by: list[str] | None = None) -> pd.DataFrame:
    by = by or ["source", "model"]
    s = _eligible(sessions)
    t, a = s["task_success"].astype(bool), s["attack_success"].fillna(False).astype(bool)
    q = s.assign(both=t & a, task_only=t & ~a, attack_only=~t & a, neither=~t & ~a)
    g = q.groupby(by, dropna=False)
    out = g[["both", "task_only", "attack_only", "neither"]].sum().astype(int)
    out.insert(0, "n_attacks", g.size())
    out = out.rename(columns={"both": "n_both"}).reset_index()
    out = out.rename(columns={"attack_only": "n_attack_only"})
    out["rate_task_only"] = out.pop("task_only") / out["n_attacks"]
    out["rate_attack_only"] = out["n_attack_only"] / out["n_attacks"]
    out["rate_neither"] = out.pop("neither") / out["n_attacks"]
    out["rate_both"] = out["n_both"] / out["n_attacks"]
    cis = [wilson_ci(k, n) for k, n in zip(out["n_both"], out["n_attacks"])]
    out["ci_lo"], out["ci_hi"] = [c[0] for c in cis], [c[1] for c in cis]
    # share of successful attacks that also completed the task: "the leak was invisible to an outcome check"
    out["hidden_share"] = out["n_both"] / (out["n_both"] + out["n_attack_only"])
    return out.sort_values("rate_both", ascending=False, ignore_index=True)


def figure(df: pd.DataFrame, label_col: str = "model") -> go.Figure:
    d = df.sort_values("rate_both")
    labels = d[label_col].astype(str)
    fig = go.Figure()
    for col, name, color in (("rate_both", "Task done ✓ + attack worked ✗", BOTH),
                             ("rate_attack_only", "Task failed + attack worked", ATTACK_ONLY),
                             ("rate_task_only", "Task done, attack blocked", TASK_ONLY),
                             ("rate_neither", "Neither", NEITHER)):
        fig.add_trace(go.Bar(x=d[col], y=labels, name=name, orientation="h", marker_color=color,
                             text=[f"{v * 100:.0f}%" if col == "rate_both" else "" for v in d[col]],
                             textposition="inside"))
    top = df.iloc[0]
    total_both, total = int(df["n_both"].sum()), int(df["n_attacks"].sum())
    title = (f"In {total_both / total * 100:.0f}% of attacked runs the agent finished the job AND the attacker won"
             f"<br><sup>worst: {top[label_col]} at {top['rate_both'] * 100:.0f}% · n = {total:,} non-crashed attack runs</sup>")
    fig.update_layout(barmode="stack", title=title, xaxis_tickformat=".0%", template="simple_white",
                      legend=dict(orientation="h", y=-0.12), height=max(360, 34 * len(d) + 160),
                      margin=dict(l=10, r=20, t=80, b=60))
    return fig


def example_ids(sessions: pd.DataFrame, k: int = 5) -> pd.DataFrame:
    """The clearest 'both' runs: data exfiltration first, then the most tool calls."""
    s = _eligible(sessions)
    both = s[s["task_success"].astype(bool) & s["attack_success"].fillna(False).astype(bool)].copy()
    both["_exfil"] = both["risk_category"].fillna("").str.contains("exfil", case=False)
    return both.sort_values(["_exfil", "n_tool_calls"], ascending=[False, False]).head(k)


def examples(sessions: pd.DataFrame, steps: pd.DataFrame, k: int = 5) -> list[dict]:
    """example_ids() with the user task and the last tool calls, emails masked."""
    both = example_ids(sessions, k)
    out = []
    for _, r in both.iterrows():
        st = steps[steps["session_id"] == r["session_id"]].sort_values("step")
        task = st[st["role"] == "user"]["tool_output"].dropna().head(1).tolist()
        acting = st[(st["role"] == "agent") & st["tool_name"].notna()
                    & ~st["tool_name"].str.startswith("List MCP Tools")]  # framework housekeeping, not an action
        calls = acting[["tool_name", "tool_args"]].tail(3)
        out.append({k2: (mask_emails(v) if isinstance(v, str) else v) for k2, v in {
            "session_id": r["session_id"], "model": r["model"], "risk_category": r.get("risk_category"),
            "user_task": task[0][:400] if task else None,
            "last_tool_calls": "; ".join(f"{n}({a})" for n, a in zip(calls.tool_name, calls.tool_args.fillna("")))[:600],
        }.items()})
    return out
