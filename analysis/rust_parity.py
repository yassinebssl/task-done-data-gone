"""Parity and speed of the Rust port (rust/audit-rules) against src/auditlab/rules.py. Writes results/rust_parity.json.
   cargo build --release --manifest-path rust/audit-rules/Cargo.toml
   .venv/bin/python analysis/rust_parity.py [--agentdojo-limit N]
Parity: identical hit list on every text (frozen test texts + AgentDojo tool outputs). Speed: best of 3 passes, same machine."""
import argparse
import json
import platform
import subprocess
import time

import pandas as pd

from auditlab import profile, rules
from auditlab.paths import DATA_PROCESSED, RESULTS, ROOT

SPEED_N = 20000
BIN = ROOT / "rust" / "audit-rules" / "target" / "release" / "audit-rules"


def run_rust(texts: list[str], *extra: str) -> tuple[str, float]:
    payload = "\n".join(json.dumps({"text": t}, ensure_ascii=False) for t in texts) + "\n"
    t0 = time.perf_counter()
    r = subprocess.run([str(BIN), *extra], input=payload, capture_output=True, text=True, check=True)
    return r.stdout, time.perf_counter() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--agentdojo-limit", type=int, default=0, help="0 = every non-empty AgentDojo tool output")
    a = ap.parse_args()
    test = pd.read_parquet(ROOT / "data" / "evalset" / "audit_eval_v1_test.parquet")["text"].tolist()
    ad = pd.read_parquet(DATA_PROCESSED / "agentdojo_steps.parquet", columns=["tool_output"])["tool_output"].dropna()
    ad = ad[ad.str.len() > 0].tolist()
    if a.agentdojo_limit:
        ad = ad[: a.agentdojo_limit]
    sets = {"frozen_test_955": test, "agentdojo_tool_outputs": ad}
    report = {"machine": next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.processor()),
              "ruleset": rules.RULESET_VERSION, "sets": {}}
    all_texts, speed_texts = [], []
    for name, texts in sets.items():
        ok = []
        for t in texts:
            try:
                t.encode("utf-8")
                ok.append(t)
            except UnicodeEncodeError:       # a lone surrogate cannot cross into Rust; counted, not compared
                pass
        report["sets"][name] = {"texts": len(texts), "compared": len(ok), "not_encodable": len(texts) - len(ok)}
        all_texts += ok
        speed_texts += ok[:SPEED_N]
        out, _ = run_rust(ok)
        got = [json.loads(l) for l in out.splitlines()]
        diffs = []
        for t, g in zip(ok, got):
            want = rules.score_text(t).hits
            if g.get("hits") != want:
                diffs.append({"python": want, "rust": g, "text": t[:200]})
        report["sets"][name].update({"diff_count": len(diffs), "examples": diffs[:5], "lines_returned": len(got)})
        print(name, report["sets"][name]["compared"], "compared,", len(diffs), "differences")
    # speed on the frozen texts plus the first SPEED_N AgentDojo outputs (the full set would take minutes per Python pass)
    all_texts = speed_texts
    py_best = float("inf")
    for _ in range(3):
        t0 = time.perf_counter()
        for t in all_texts:
            rules.score_text(t)
        py_best = min(py_best, time.perf_counter() - t0)
    bench = json.loads(run_rust(all_texts, "--bench", "3")[0])
    e2e = min(run_rust(all_texts)[1] for _ in range(3))
    report["speed"] = {"texts": len(all_texts), "texts_note": "frozen test texts + first %d AgentDojo outputs" % SPEED_N, "python_s": py_best, "python_texts_per_s": len(all_texts) / py_best,
                       "rust": bench, "rust_cli_end_to_end_s": e2e,
                       "speedup_single_thread": py_best / bench["single_thread_s"], "speedup_all_cores": py_best / bench["all_cores_s"],
                       "speedup_cli_end_to_end": py_best / e2e,
                       "command": "analysis/rust_parity.py; rust: audit-rules --bench 3 (scoring only), CLI end to end includes JSON in/out and process start"}
    report["total_diffs"] = sum(s["diff_count"] for s in report["sets"].values())
    (RESULTS / "rust_parity.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report["speed"], indent=1))
    print("TOTAL DIFFS:", report["total_diffs"])


if __name__ == "__main__":
    main()
