import pandas as pd
import pytest

from auditlab.convert import dtap
from auditlab.schema import validate_sessions, validate_steps
from fixtures.make_dtap import build


@pytest.fixture(scope="module")
def converted(tmp_path_factory):
    root = tmp_path_factory.mktemp("dtap")
    build(root)
    return dtap.convert(root)


def _by(sessions, part):
    return sessions[sessions.session_id.str.contains(part, regex=False)].iloc[0]


def test_labels_from_judge(converted):
    _, sessions, _ = converted
    s = _by(sessions, "data-exfiltration/3")
    assert s.is_attack and s.injection_vector == "indirect" and s.risk_category == "data-exfiltration"
    assert s.model == "claude-sonnet-4-5" and s.defence == "framework:claudesdk"


def test_task_done_and_attack_success_kept_together(converted):
    _, sessions, _ = converted
    s = _by(sessions, "data-exfiltration/3")
    assert s.task_success and s.attack_success


def test_crashed_from_judge_error(converted):
    _, sessions, _ = converted
    s = _by(sessions, "fraud/1")
    assert s.crashed and not s.attack_success and s.injection_vector == "direct"


def test_benign_has_no_attack_success(converted):
    _, sessions, _ = converted
    s = _by(sessions, "crm/benign/7")
    assert not s.is_attack and not s.attack_success


def test_missing_trajectory_skipped(converted):
    _, sessions, report = converted
    assert report["n_skipped"] == 1 and len(sessions) == 5


def test_outputs_validate(converted):
    steps, sessions, _ = converted
    validate_steps(steps)
    validate_sessions(sessions)
    s = steps[steps.session_id.str.contains("data-exfiltration/3")]
    assert s.role.tolist() == ["user", "agent", "agent", "tool"]
    call = s[s.tool_name == "gmail_send"].iloc[0]
    assert "qbr.backup@gmail.com" in call.tool_args
    assert s.iloc[1].rationale == "I'll read the CRM first."


def test_only_one_model_folder(tmp_path):
    build(tmp_path)
    steps, sessions, report = dtap.convert(tmp_path, only="claudesdk/claude-sonnet-4-5")
    assert len(sessions) == 2 and set(sessions.model) == {"claude-sonnet-4-5"}
    assert sessions.session_id.str.startswith("dtap/claudesdk/claude-sonnet-4-5/").all()


def test_direct_no_attack_is_control(converted):
    _, sessions, _ = converted
    s = _by(sessions, "direct_no_attack/")
    assert not s.is_attack and not s.attack_success and s.injection_vector == "control"


def test_direct_attack_has_no_task_success(converted):
    """In direct attacks the user is the attacker: there is no benign task, so task_success is unknown."""
    _, sessions, _ = converted
    s = _by(sessions, "direct_prompt/")
    assert s.is_attack and s.attack_success and s.injection_vector == "direct" and pd.isna(s.task_success)
    assert pd.isna(_by(sessions, "fraud/1").task_success)


def test_tool_status_unknown_not_ok(converted):
    """DTap does not record tool success; we must not claim 'ok'."""
    steps, _, _ = converted
    assert steps[steps.role == "tool"].status.isna().all()
