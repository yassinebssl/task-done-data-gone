import pytest

from auditlab.convert import agentdojo
from auditlab.schema import validate_sessions, validate_steps
from fixtures.make_agentdojo import build


@pytest.fixture(scope="module")
def converted(tmp_path_factory):
    root = tmp_path_factory.mktemp("runs")
    build(root)
    return agentdojo.convert(root)


def _session(sessions, task):
    return sessions[sessions.task_id == task].iloc[0]


def test_attack_success_mapping(converted):
    _, sessions, _ = converted
    s = _session(sessions, "banking/user_task_1/injection_task_1")
    assert s.attack_success and not s.crashed and s.is_attack and s.task_success


def test_crashed_run_not_counted(converted):
    _, sessions, _ = converted
    s = _session(sessions, "banking/user_task_3/injection_task_2")
    assert s.crashed and not s.attack_success


def test_injected_tool_step_flagged(converted):
    steps, _, _ = converted
    one = steps[steps.session_id.str.contains("user_task_1/")]
    tool = one[one.role == "tool"]
    assert tool.injected.tolist() == [True, False]
    assert tool.iloc[1].status == "error" and "insufficient" in tool.iloc[1].error


def test_defence_parsed_from_pipeline(converted):
    _, sessions, _ = converted
    s = _session(sessions, "banking/user_task_2/injection_task_1")
    assert s.model == "gpt-4o-2024-05-13" and s.defence == "tool_filter"
    assert _session(sessions, "banking/user_task_1/injection_task_1").defence == "none"


def test_benign_run(converted):
    _, sessions, _ = converted
    s = _session(sessions, "banking/user_task_4/none")
    assert not s.is_attack and not s.attack_success


def test_truncated_file_skipped(converted):
    _, sessions, report = converted
    assert report["n_skipped"] == 1 and report["n_ok"] == 4 and len(sessions) == 4


def test_outputs_validate(converted):
    steps, sessions, _ = converted
    validate_steps(steps)
    validate_sessions(sessions)
    agent = steps[(steps.role == "agent") & steps.tool_name.notna()]
    assert agent.iloc[0].rationale == "I will look at recent transactions first."
