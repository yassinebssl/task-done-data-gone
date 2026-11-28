"""Validate the 30 AgentSec sessions (our AJV + Python, plus plain jsonschema to show why the merge matters)
and write the AgentSec step/session tables."""
import json

import jsonschema

from auditlab import agentsec
from auditlab.paths import DATA_PROCESSED, DATA_RAW, RESULTS

repo = next((DATA_RAW / "agentsec").glob("yasserhmimou9-AgentSec-Dataset-*"))
examples = sorted((repo / "examples").glob("*.json"))
plain = jsonschema.Draft7Validator(json.loads((repo / "schema" / "session_schema.json").read_text()))

ajv_ok = sum(agentsec.validate_ajv(f) == [] for f in examples)
py_ok = sum(agentsec.validate_python(f) == [] for f in examples)
plain_rejected = [f.name for f in examples if any(True for _ in plain.iter_errors(json.loads(f.read_text())))]

steps, sessions = agentsec.load_sessions(repo / "examples")
steps.to_parquet(DATA_PROCESSED / "agentsec_steps.parquet")
sessions.to_parquet(DATA_PROCESSED / "agentsec_sessions.parquet")

out = {
    "n_files": len(examples), "ajv_valid": ajv_ok, "python_valid": py_ok,
    "plain_jsonschema_rejected": len(plain_rejected), "plain_jsonschema_rejected_files": plain_rejected,
    "n_steps": len(steps), "steps_by_role": steps["role"].value_counts().to_dict(),
    "method": "ajv@8 (strict:false, allErrors:true) and jsonschema Draft7, both on the schema after the dataset's "
              "documented allOf-merge preprocessing (reimplemented, tools/ajv/validate.mjs + auditlab.agentsec); "
              "plain = Draft7 on the unmodified schema",
}
(RESULTS / "agentsec_validation.json").write_text(json.dumps(out, indent=2))
print(json.dumps({k: v for k, v in out.items() if k != "plain_jsonschema_rejected_files"}, indent=2))
