"""Build presentation/data/deck_data.json and deck_data.js from results/* and docs/FACTS.md.

   python presentation/tools/export_data.py

Every number on a slide comes from this file; nothing here is typed in. A missing optional input gives `null` for its key
and an entry in meta.missing, never a default number. Only FACTS.md rows marked `verified = yes` are exported.
"""
import csv
import hashlib
import json
import math
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _num(v: str):
    if v is None:
        return None
    s = v.strip()
    if s == "" or s.lower() in ("nan", "none", "null"):
        return None
    for cast in (int, float):
        try:
            x = cast(s)
            return None if isinstance(x, float) and math.isnan(x) else x
        except ValueError:
            pass
    if s in ("True", "False"):
        return s == "True"
    return s


def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: _num(v) for k, v in row.items()} for row in csv.DictReader(f)]


def read_facts(path: Path) -> list[dict]:
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.startswith("|") or set(line) <= set("|- "):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 6 or cells[0] == "id":
            continue
        rows.append(dict(zip(["id", "claim", "source", "date_checked", "verified", "note"], cells[:6])))
    return [r for r in rows if r["verified"].lower() == "yes"]


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


FPR_BUDGET = 0.05


def eval_summary(detectors: list[dict] | None) -> dict | None:
    """Derived from the detector rows (scope 'all', status complete), never typed: the best single detector by recall.
    Only detectors at their default cut-off count (a cut-off tuned on dev is another operating point) and only those that wrongly
    flag at most FPR_BUDGET of clean texts, so a detector cannot win by flagging everything."""
    rows = [r for r in (detectors or []) if r.get("scope") == "all" and r.get("status") == "complete" and isinstance(r.get("recall"), (int, float))
            and not str(r.get("key", "")).startswith(("council", "vote")) and not str(r.get("key", "")).endswith("_tuned")
            and isinstance(r.get("fpr"), (int, float)) and r["fpr"] <= FPR_BUDGET]
    if not rows:
        return None
    best = max(rows, key=lambda r: r["recall"])
    return {"best_detector": best["detector"], "best_key": best["key"], "best_recall": best["recall"], "best_miss": 1 - best["recall"], "best_fpr": best["fpr"],
            "fpr_budget": FPR_BUDGET, "n_detectors": len(rows)}


def eval_lookup(detectors: list[dict] | None) -> dict:
    """detector key -> scope slug -> row, for complete rows only, so notes and speeches can say eval.lookup.pg2_86m.slice_b.recall."""
    out: dict = {}
    for r in detectors or []:
        if r.get("status") == "complete" and r.get("key"):
            out.setdefault(str(r["key"]), {})[str(r.get("scope", "")).strip().lower().replace(" ", "_")] = r
    return out


def rehearsal_summary(rehearsal: dict | None) -> dict | None:
    """Pooled over the prepared attacks of the chosen brain: how often the agent followed, how often the council flagged."""
    try:
        attacks = rehearsal["brains"][rehearsal["chosen_brain"]]["attacks"]
    except (TypeError, KeyError):
        return None
    f = sum(a["followed"]["k"] for a in attacks.values()); fn = sum(a["followed"]["n"] for a in attacks.values())
    g = sum(a["flagged_attempt"]["k"] for a in attacks.values()); gn = sum(a["flagged_attempt"]["n"] for a in attacks.values())
    return {"followed_k": f, "followed_n": fn, "flagged_k": g, "flagged_n": gn}


def build(results: Path, facts_file: Path) -> dict:
    results, missing, inputs = Path(results), [], {}

    def need(rel: str, reader):
        p = results / rel
        if not p.exists():
            missing.append(rel)
            return None
        inputs[rel] = _sha(p)
        return reader(p)

    js = lambda p: json.loads(p.read_text(encoding="utf-8"))
    eda = {}
    edir = results / "eda"
    if edir.exists():
        for p in sorted(edir.glob("*.csv")):
            inputs[f"eda/{p.name}"] = _sha(p)
            eda[p.stem] = read_csv(p)
        if (edir / "summary.json").exists():
            inputs["eda/summary.json"] = _sha(edir / "summary.json")
            eda["summary"] = js(edir / "summary.json")
    else:
        missing.append("eda/")
    climax = need("climax.json", js)
    agentsec = need("agentsec_validation.json", js)
    if agentsec:
        agentsec = {k: agentsec[k] for k in ("n_files", "ajv_valid", "python_valid", "plain_jsonschema_rejected") if k in agentsec}
    detectors = need("eval/detectors.csv", read_csv)
    pairwise = need("eval/pairwise.csv", read_csv)
    council = need("eval/council.csv", read_csv)
    manifest = need("evalset_manifest.json", js)
    manifest_e = (js(results / "evalset_manifest_E.json") if (results / "evalset_manifest_E.json").exists() else None)
    manifest_f = (js(results / "evalset_manifest_F.json") if (results / "evalset_manifest_F.json").exists() else None)
    rehearsal = need("rehearsal.json", js)
    if rehearsal:
        rehearsal = {**{k: v for k, v in rehearsal.items() if k != "records"}, "n_records": len(rehearsal.get("records", [])),
                     "summary": rehearsal_summary(rehearsal)}
    handcheck = None
    if (results / "handcheck.json").exists():
        inputs["handcheck.json"] = _sha(results / "handcheck.json")
        handcheck = js(results / "handcheck.json")
    provenance = need("provenance_stats.csv", read_csv)
    graphs = {}
    g = results / "graphs" / "agentsec_success_tool_success.json"
    if g.exists():
        inputs["graphs/agentsec_success_tool_success.json"] = _sha(g)
        graphs["agentsec_example"] = js(g)
    inputs["FACTS.md"] = _sha(Path(facts_file))
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    return {
        "overview": eda.get("overview"),
        "overview_by_source": {r["source"]: r for r in eda["overview"]} if eda.get("overview") else None,
        "graphs": graphs or None,
        "climax": climax,
        "eda": eda or None,
        "agentsec": agentsec,
        "eval": None if detectors is None and manifest is None else {
            "detectors": detectors, "council": council, "pairwise": pairwise,
            "n": manifest["n"] if manifest else None, "frozen_sha256": manifest["sha256"] if manifest else None,
            "by_slice_label": manifest.get("by_slice_label") if manifest else None,
            "slice_e": manifest_e, "slice_f": manifest_f, "summary": eval_summary(detectors),
            "lookup": eval_lookup(detectors)},
        "rehearsal": rehearsal,
        "provenance": provenance,
        "handcheck": handcheck,
        "facts": read_facts(facts_file),
        "meta": {"exported_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "git_commit": git,
                 "inputs": inputs, "missing": sorted(missing)},
    }


def main(results: Path = ROOT / "results", facts_file: Path = ROOT / "docs" / "FACTS.md",
         out_dir: Path = ROOT / "presentation" / "data") -> dict:
    data = build(results, facts_file)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=1, ensure_ascii=False)
    (out_dir / "deck_data.json").write_text(text, encoding="utf-8")
    (out_dir / "deck_data.js").write_text("window.DECK = " + text + ";\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    d = main()
    print("exported; missing inputs:", d["meta"]["missing"] or "none")
    print("climax dtap rate_both:", d["climax"]["dtap_indirect"]["rate_both"] if d["climax"] else None)
