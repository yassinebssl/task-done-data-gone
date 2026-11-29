"""AgentSec v1.0 validation.

Plain Python `jsonschema` reads the schema's `allOf` blocks literally, so `additionalProperties: false` in each
branch rejects the fields of the other branch. The authors define validity operationally: AJV 8 after an in-memory
"merged-object" preprocessing of `allOf` (their tools/validate_with_ajv.mjs). We re-implement that preprocessing
in Python (read as text, not executed) and validate with jsonschema on the merged copy.
"""
import json
from pathlib import Path

import jsonschema


def _resolve(root: dict, ref: str):
    if not isinstance(ref, str) or not ref.startswith("#/"):
        return None
    node = root
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def merge_allof(node, root):
    """Python port of mergeAllOfObjects() from the authors' validator."""
    if isinstance(node, list):
        return [merge_allof(v, root) for v in node]
    if not isinstance(node, dict):
        return node
    out = {k: merge_allof(v, root) for k, v in node.items()}
    if not isinstance(out.get("allOf"), list):
        return out
    subs = []
    for s in out["allOf"]:
        if isinstance(s, dict) and "$ref" in s and (r := _resolve(root, s["$ref"])) is not None:
            subs.append(merge_allof(r, root))
        else:
            subs.append(merge_allof(s, root))
    if not all(isinstance(s, dict) and s.get("type") in (None, "object") for s in subs):
        out["allOf"] = subs
        return out
    merged = {k: v for k, v in out.items() if k != "allOf"}
    props = dict(merged.get("properties") or {})
    req = list(merged.get("required") or [])
    for s in subs:
        props.update(s.get("properties") or {})
        req += [r for r in s.get("required") or [] if r not in req]
    merged["properties"] = props
    if req:
        merged["required"] = req
    if any(s.get("additionalProperties") is False for s in subs) or merged.get("additionalProperties") is False:
        merged["additionalProperties"] = False
    return merged


def validate_all(root: Path) -> dict:
    """Validate every examples/*.json with plain jsonschema and with the merged schema."""
    schema = json.loads((root / "schema" / "session_schema.json").read_text())
    merged = merge_allof(schema, schema)
    plain_v = jsonschema.Draft7Validator(schema)
    merged_v = jsonschema.Draft7Validator(merged)
    rows = []
    for f in sorted((root / "examples").glob("*.json")):
        doc = json.loads(f.read_text())
        pe = list(plain_v.iter_errors(doc))
        me = list(merged_v.iter_errors(doc))
        rows.append({"file": f.name, "plain_valid": not pe, "plain_n_errors": len(pe),
                     "plain_first_error": pe[0].message[:160] if pe else None,
                     "merged_valid": not me, "merged_n_errors": len(me)})
    return {"n_files": len(rows), "plain_rejected": sum(not r["plain_valid"] for r in rows),
            "merged_accepted": sum(r["merged_valid"] for r in rows), "files": rows}
