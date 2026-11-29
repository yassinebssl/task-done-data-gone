"""Task 11: the audit profile and the gate that decides whether the Rust port is worth it."""
import json

from auditlab import profile
from auditlab.paths import RESULTS


def _prof(rules_mean, pg2_mean, batch_rate, workload=400_000):
    s = lambda m: {"n": 10, "p50": m, "p95": m, "mean": m}  # noqa: E731
    return {"rules_ms": s(rules_mean), "pg2_ms": s(pg2_mean), "safeguard_ms": s(0.0),
            "batch_texts_per_s": batch_rate, "batch_workload_texts": workload}


def test_gate_says_no_for_the_rehearsal_numbers_with_a_fast_batch():
    # rehearsal: rules about 0.4 ms, Prompt Guard 32 ms on average; a 400k-text batch at 10k texts/s takes 40 s
    assert profile.should_port(_prof(0.45, 32.5, 10_000)) is False


def test_gate_says_yes_when_rules_dominate_the_live_step():
    assert profile.should_port(_prof(5.0, 1.0, 100_000)) is True


def test_gate_says_yes_when_the_batch_workload_is_long():
    assert profile.should_port(_prof(0.45, 32.5, 2_000, workload=413_196)) is True


def test_live_stages_drops_calls_that_did_not_happen():
    rehearsal = {"records": [{"judge_ms": {"rules": [0.5, 0.7], "pg2": [0.0, 300.0], "safeguard": [0.0, 0.0]}}]}
    st = profile.live_stages(rehearsal)
    assert st["rules_ms"]["n"] == 2 and st["pg2_ms"]["n"] == 1 and st["safeguard_ms"]["n"] == 0


def test_profile_file_has_all_stages():
    p = json.loads((RESULTS / "profile_audit.json").read_text())
    for k in ("rules_ms", "pg2_ms", "safeguard_ms", "batch_texts_per_s", "batch_workload_texts", "machine", "port"):
        assert k in p, k
    assert p["port"] == profile.should_port(p)
