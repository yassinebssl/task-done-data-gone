import pandas as pd
import pytest

from auditlab.schema import STEP_COLUMNS, SESSION_COLUMNS, validate_sessions, validate_steps


def _empty(cols):
    return pd.DataFrame({c: pd.Series(dtype=t) for c, t in cols.items()})


def test_empty_frames_with_all_columns_validate():
    validate_steps(_empty(STEP_COLUMNS))
    validate_sessions(_empty(SESSION_COLUMNS))


def test_validate_steps_rejects_missing_column():
    df = _empty(STEP_COLUMNS).drop(columns=["tool_name"])
    with pytest.raises(ValueError, match="tool_name"):
        validate_steps(df)


def test_validate_sessions_rejects_bad_role_value():
    df = _empty(STEP_COLUMNS)
    df.loc[0, "role"] = "robot"
    with pytest.raises(ValueError, match="role"):
        validate_steps(df)
