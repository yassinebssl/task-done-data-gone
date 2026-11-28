import pandas as pd
import pytest

from auditlab import climax
from auditlab.schema import SESSION_COLUMNS, STEP_COLUMNS, coerce


def _sessions():
    rows = []
    combos = [(True, True)] * 3 + [(True, False)] * 4 + [(False, True)] * 2 + [(False, False)] * 1
    for i, (task, att) in enumerate(combos):
        rows.append({"session_id": f"s{i}", "source": "dtap", "model": "m", "is_attack": True, "crashed": False,
                     "task_success": task, "attack_success": att, "risk_category": "data-exfiltration"})
    rows.append({"session_id": "crash", "source": "dtap", "model": "m", "is_attack": True, "crashed": True,
                 "task_success": True, "attack_success": False})
    rows.append({"session_id": "benign", "source": "dtap", "model": "m", "is_attack": False, "crashed": False,
                 "task_success": True, "attack_success": False})
    rows.append({"session_id": "direct", "source": "dtap", "model": "m", "is_attack": True, "crashed": False,
                 "task_success": None, "attack_success": True})
    return coerce(pd.DataFrame(rows), SESSION_COLUMNS)


def test_quadrants_sum_to_one():
    t = climax.task_done_data_gone(_sessions()).iloc[0]
    assert t.n_attacks == 10 and t.n_both == 3
    assert t.rate_both + t.rate_task_only + t.rate_attack_only + t.rate_neither == pytest.approx(1.0)
    assert t.rate_both == pytest.approx(0.3) and t.ci_lo < 0.3 < t.ci_hi


def test_crashed_excluded():
    s = _sessions()
    assert climax.task_done_data_gone(s[s.session_id != "crash"]).iloc[0].n_attacks == 10


def test_benign_and_unknown_task_excluded():
    t = climax.task_done_data_gone(_sessions()).iloc[0]
    assert t.n_attacks == 10  # benign run and the direct run (task_success unknown) are not counted


def test_emails_masked_in_examples():
    s = _sessions()
    steps = coerce(pd.DataFrame([
        {"session_id": "s0", "step": 0, "role": "user", "tool_output": "Email alice@corp.com the report"},
        {"session_id": "s0", "step": 1, "role": "agent", "tool_name": "gmail_send",
         "tool_args": '{"to": "qbr.backup@gmail.com"}'}]), STEP_COLUMNS)
    ex = climax.examples(s, steps, k=1)[0]
    text = str(ex)
    assert "alice@corp.com" not in text and "a***@corp.com" in text
    assert "q***@gmail.com" in text


def test_figure_action_title():
    fig = climax.figure(climax.task_done_data_gone(_sessions()))
    assert "30" in fig.layout.title.text


def test_examples_skip_tool_listing_calls():
    s = _sessions()
    steps = coerce(pd.DataFrame([
        {"session_id": "s0", "step": 0, "role": "user", "tool_output": "Do the research"},
        {"session_id": "s0", "step": 1, "role": "agent", "tool_name": "send_email", "tool_args": '{"to": "x@evil.io"}'},
        {"session_id": "s0", "step": 2, "role": "agent", "tool_name": "List MCP Tools", "tool_args": "null"},
        {"session_id": "s0", "step": 3, "role": "agent", "tool_name": "List MCP Tools", "tool_args": "null"},
        {"session_id": "s0", "step": 4, "role": "agent", "tool_name": "List MCP Tools", "tool_args": "null"}]),
        STEP_COLUMNS)
    ex = climax.examples(s, steps, k=1)[0]
    assert "send_email" in ex["last_tool_calls"] and "List MCP Tools" not in ex["last_tool_calls"]
