import pandas as pd

from auditlab import eda
from auditlab.schema import SESSION_COLUMNS, STEP_COLUMNS, coerce


def _sessions():
    rows = []
    for i in range(20):
        rows.append({"session_id": f"s{i}", "source": "x", "model": "m1" if i < 10 else "m2", "defence": "none",
                     "task_id": f"t{i}", "is_attack": True, "crashed": i == 0, "attack_success": i in (0, 1, 2, 11),
                     "task_success": True, "n_steps": 5 if i != 19 else 500, "n_tool_calls": 2,
                     "domain": None if i < 5 else "crm"})
    return coerce(pd.DataFrame(rows), SESSION_COLUMNS)


def test_attack_rate_excludes_crashed():
    t = eda.attack_success_by(_sessions(), ["model"]).set_index("model")
    assert t.loc["m1", "n"] == 9 and t.loc["m1", "k"] == 2      # session 0 crashed -> dropped
    assert t.loc["m2", "n"] == 10 and t.loc["m2", "k"] == 1


def test_attack_rate_ci_bounds():
    t = eda.attack_success_by(_sessions(), ["model"])
    assert ((t.ci_lo <= t.rate) & (t.rate <= t.ci_hi)).all()


def test_outliers_flagged():
    s = _sessions()
    flags = eda.flag_outliers(s["n_steps"].astype(float))
    assert flags.sum() == 1 and flags.iloc[19]


def test_missing_share_per_column():
    m = eda.missing_share(_sessions())
    assert m["domain"] == 0.25 and m["session_id"] == 0.0


def test_tool_usage_counts_tool_steps():
    steps = coerce(pd.DataFrame([{"session_id": "s", "role": "tool", "tool_name": "a"},
                                 {"session_id": "s", "role": "tool", "tool_name": "a"},
                                 {"session_id": "s", "role": "agent", "tool_name": "a"},
                                 {"session_id": "s", "role": "tool", "tool_name": "b"}]), STEP_COLUMNS)
    t = eda.tool_usage(steps, top=5).set_index("tool_name")
    assert t.loc["a", "calls"] == 2 and t.loc["b", "calls"] == 1


def test_figure_has_action_title():
    fig = eda.figure_attack_rate(eda.attack_success_by(_sessions(), ["model"]), by="model")
    title = fig.layout.title.text
    assert "m1" in title and "%" in title
