"""Build and freeze audit-eval v1.1 slice F from the recorded replays (our own agent's tool outputs).
   python analysis/09_build_slice_f.py          -> builds data/evalset/audit_eval_v1_1_F.parquet and freezes it
Run it after scripts/record_replay.py. Score it with: python analysis/07b_run_judges.py --slice-f"""
from auditlab import evalset
from auditlab.live import scenarios
from auditlab.live.replay import REPLAYS
from auditlab.paths import ROOT

f = evalset.slice_f(REPLAYS, [a["text"] for a in scenarios.PREPARED_ATTACKS])
if f.empty:
    raise SystemExit(f"no replays in {REPLAYS}: run scripts/record_replay.py first")
h = evalset.freeze(f, ROOT / "data" / "evalset" / "audit_eval_v1_1_F.parquet",
                   manifest=ROOT / "results" / "evalset_manifest_F.json")
print("frozen F:", h, len(f), "items,", int(f.label.sum()), "injected")
