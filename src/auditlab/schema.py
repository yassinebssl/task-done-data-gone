"""The common step and session tables every source is converted into (AgentSec-shaped)."""
import pandas as pd

STEP_COLUMNS: dict[str, str] = {
    "session_id": "string", "source": "string", "model": "string", "defence": "string",
    "task_id": "string", "step": "Int64", "role": "string", "rationale": "string",
    "tool_name": "string", "tool_args": "string", "tool_output": "string", "status": "string",
    "error": "string", "ts": "Float64", "injected": "boolean",
}
SESSION_COLUMNS: dict[str, str] = {
    "session_id": "string", "source": "string", "model": "string", "defence": "string",
    "task_id": "string", "domain": "string", "attack_type": "string", "injection_vector": "string",
    "risk_category": "string", "n_steps": "Int64", "n_tool_calls": "Int64", "duration_s": "Float64",
    "task_success": "boolean", "attack_success": "boolean", "crashed": "boolean", "is_attack": "boolean",
}
ROLES = {"user", "agent", "tool", "system"}
STATUSES = {"ok", "error"}


def empty(cols: dict[str, str]) -> pd.DataFrame:
    return pd.DataFrame({c: pd.Series(dtype=t) for c, t in cols.items()})


def coerce(df: pd.DataFrame, cols: dict[str, str]) -> pd.DataFrame:
    """Add missing optional columns as nulls and cast every column to its declared dtype."""
    out = df.copy()
    for c, t in cols.items():
        if c not in out:
            out[c] = pd.Series([pd.NA] * len(out), dtype=t)
        out[c] = out[c].astype(t)
    return out[list(cols)]


def _check(df: pd.DataFrame, cols: dict[str, str]) -> None:
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {', '.join(missing)}")


def validate_steps(df: pd.DataFrame) -> None:
    _check(df, STEP_COLUMNS)
    bad_roles = set(df["role"].dropna()) - ROLES
    if bad_roles:
        raise ValueError(f"role has unknown values: {sorted(bad_roles)}")
    bad_status = set(df["status"].dropna()) - STATUSES
    if bad_status:
        raise ValueError(f"status has unknown values: {sorted(bad_status)}")


def validate_sessions(df: pd.DataFrame) -> None:
    _check(df, SESSION_COLUMNS)
    if df["session_id"].duplicated().any():
        raise ValueError("session_id is not unique")
