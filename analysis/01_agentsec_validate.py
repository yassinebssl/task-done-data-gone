"""Step 1: load and validate AgentSec. Gate: plain jsonschema rejects 30/30, merged accepts 30/30."""
import json

from auditlab.agentsec import validate_all
from auditlab.paths import DATA_RAW, RESULTS

root = next((DATA_RAW / "agentsec").glob("yasserhmimou9-AgentSec-Dataset-*"))
res = validate_all(root)
(RESULTS / "agentsec_validation.json").write_text(json.dumps(res, indent=2))
print(f"files={res['n_files']} plain_rejected={res['plain_rejected']} merged_accepted={res['merged_accepted']}")
print("example plain error:", res["files"][0]["plain_first_error"])
