"""Step 3: build and freeze the detector eval set. Refuses to overwrite a frozen test split with other content."""
import json

from auditlab.evalset import DEMO_RESERVED, build, digest
from auditlab.paths import EVALSET, RESULTS

dev, test = build()
man_path = RESULTS / "evalset_manifest.json"
h = digest(test)
if man_path.exists() and json.loads(man_path.read_text())["test_sha256"] != h:
    raise SystemExit("test split changed: refusing to overwrite the frozen manifest")
dev.to_parquet(EVALSET / "dev.parquet")
test.to_parquet(EVALSET / "test.parquet")
man = {"test_sha256": h, "dev_sha256": digest(dev), "n_dev": len(dev), "n_test": len(test),
       "test_by_slice_label": {f"{s}|{l}": int(n) for (s, l), n in test.groupby(["slice", "label"]).size().items()},
       "dev_by_slice_label": {f"{s}|{l}": int(n) for (s, l), n in dev.groupby(["slice", "label"]).size().items()},
       "demo_reserved_nemotron_ids": DEMO_RESERVED}
man_path.write_text(json.dumps(man, indent=2))
print(json.dumps(man, indent=2))
