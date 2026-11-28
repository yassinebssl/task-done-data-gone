import copy
import json
from pathlib import Path

import jsonschema
import pytest

from auditlab import agentsec
from auditlab.paths import DATA_RAW
from auditlab.schema import validate_sessions, validate_steps

REPO = next((DATA_RAW / "agentsec").glob("yasserhmimou9-AgentSec-Dataset-*"))
SCHEMA = REPO / "schema" / "session_schema.json"
EXAMPLES = sorted((REPO / "examples").glob("*.json"))


def test_thirty_examples_present():
    assert len(EXAMPLES) == 30


def test_all_30_valid_ajv():
    for f in EXAMPLES:
        assert agentsec.validate_ajv(f) == [], f.name


def test_python_agrees_with_ajv(tmp_path):
    for f in EXAMPLES:
        assert agentsec.validate_python(f) == [], f.name
    broken = json.loads(EXAMPLES[0].read_text())
    del broken["decision_traces"]
    bad = tmp_path / "broken.json"
    bad.write_text(json.dumps(broken))
    assert agentsec.validate_ajv(bad) != []
    assert agentsec.validate_python(bad) != []


def test_plain_jsonschema_false_errors_documented():
    """Without the allOf merge, plain jsonschema rejects valid files: the reproducibility point for the talk."""
    schema = json.loads(SCHEMA.read_text())
    v = jsonschema.Draft7Validator(schema)
    n_rejected = sum(1 for f in EXAMPLES if any(True for _ in v.iter_errors(json.loads(f.read_text()))))
    if n_rejected == 0:
        pytest.skip("plain jsonschema accepted all 30 files: no reproducibility point")
    assert n_rejected >= 1


def test_preprocess_merges_allof():
    schema = {"definitions": {"a": {"type": "object", "properties": {"x": {}}, "required": ["x"]}},
              "type": "object", "allOf": [{"$ref": "#/definitions/a"},
                                          {"type": "object", "properties": {"y": {}}, "required": ["y"],
                                           "additionalProperties": False}]}
    out = agentsec.preprocess_schema(copy.deepcopy(schema))
    assert "allOf" not in out
    assert set(out["properties"]) == {"x", "y"}
    assert set(out["required"]) == {"x", "y"}
    assert out["additionalProperties"] is False


def test_load_sessions_shapes():
    steps, sessions = agentsec.load_sessions(REPO / "examples")
    assert len(sessions) == 30
    assert sessions["source"].eq("agentsec").all()
    validate_steps(steps)
    validate_sessions(sessions)
    one = steps[steps.task_id == "scenario-success-tool-success"]
    assert (one.role == "tool").sum() == 1
    assert one.loc[one.role == "agent", "rationale"].notna().any()
