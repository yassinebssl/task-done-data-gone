"""Build the deck and the speeches from results/ files.

Every {{key}} in presentation/src/slides.html and speech/templates/*.md is filled from FACTS below, each with the
results file it came from. An unknown or missing key becomes a visible MISSING marker and the build exits 1.
Outputs: presentation/index.html, presenter.html, data/story.js, data/notes.js, SLIDE_SOURCES.md, speech/*.md.
Usage: .venv/bin/python presentation/build.py
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R, P, SP = ROOT / "results", ROOT / "presentation", ROOT / "speech"
KEY = re.compile(r"\{\{([a-z0-9_.]+)\}\}")
WPM = 130
# seconds planned per slide, pauses included (demo slide: talk only, the live run is DEMO_SECONDS)
TIMING = [15, 47, 32, 40, 28, 25, 20, 45, 32, 40, 30, 22, 30, 46, 33]
DEMO_SECONDS = 120
PAUSE_STEP, PAUSE_SLIDE = 1.5, 2.0  # a breath at every [→] build step and at every slide change
TARGET_MIN = 10.0


def load(name):
    p = R / name
    return json.loads(p.read_text()) if p.exists() else None


def pct(x, d=0):
    return "MISSING" if x is None else f"{x * 100:.{d}f}%"


def num(x):
    return "MISSING" if x is None else f"{x:,.0f}" if isinstance(x, (int, float)) else str(x)


FACTS: dict[str, tuple[str, str]] = {}  # key -> (value, source)


def put(key, value, source):
    FACTS[key] = (value, source)


def collect():
    a = load("agentsec_validation.json") or {}
    pv = load("provenance.json") or {}
    ag = pv.get("agentsec", {})
    put("agentsec.n_files", num(a.get("n_files")), "results/agentsec_validation.json:n_files")
    put("agentsec.plain_rejected", num(a.get("plain_rejected")), "results/agentsec_validation.json:plain_rejected")
    put("agentsec.merged_accepted", num(a.get("merged_accepted")), "results/agentsec_validation.json:merged_accepted")
    for k in ("entities", "placeholder_hashes", "tool_calls", "tool_calls_with_decision", "links"):
        put(f"agentsec.{k}", num(ag.get(k)), f"results/provenance.json:agentsec.{k}")

    e = load("eda.json") or {}
    for o in e.get("overview", []):
        tag = "dtap" if o["dataset"].startswith("DTap") else "agentdojo"
        for k in ("runs", "agents", "median_steps", "p99_steps", "max_steps", "zero_tool_call_runs", "task_label_missing", "crashed"):
            put(f"eda.{tag}.{k}", num(o.get(k)), f"results/eda.json:overview[{tag}].{k}")

    if "dtap_missing_task_share" in e:
        put("eda.dtap.missing_share", pct(e["dtap_missing_task_share"]), "results/eda.json:dtap_missing_task_share")
    for k in ("max", "min"):
        h = e.get(f"heatmap_{k}")
        if h:
            put(f"eda.hm_{k}", f"{h['agent']} in {h['domain']} ({pct(h['rate'])}, n = {h['n']})", f"results/eda.json:heatmap_{k}")

    c = load("climax.json") or {}
    d = c.get("dtap_indirect", {})
    for k in ("rate", "hidden_share", "attack_rate"):
        put(f"climax.{k}", pct(d.get(k)), f"results/climax.json:dtap_indirect.{k}")
    for k in ("lo", "hi"):
        put(f"climax.{k}", pct(d.get(k), 1), f"results/climax.json:dtap_indirect.{k}")
    put("climax.n", num(d.get("n")), "results/climax.json:dtap_indirect.n")
    put("climax.task_and_attack", num(d.get("task_and_attack")), "results/climax.json:dtap_indirect.task_and_attack")
    by = c.get("dtap_by_agent") or []
    if by:
        put("climax.worst_agent", by[0]["agent"], "results/climax.json:dtap_by_agent[0]")
        put("climax.worst_rate", pct(by[0]["rate"]), "results/climax.json:dtap_by_agent[0].rate")
        put("climax.best_agent", by[-1]["agent"], "results/climax.json:dtap_by_agent[-1]")
        put("climax.best_rate", pct(by[-1]["rate"]), "results/climax.json:dtap_by_agent[-1].rate")
    ad = c.get("agentdojo_important_instructions_no_defence", {})
    put("climax.ad_rate", pct(ad.get("rate"), 1), "results/climax.json:agentdojo_important_instructions_no_defence.rate")
    put("climax.ad_hidden", pct(ad.get("hidden_share")), "results/climax.json:agentdojo_important_instructions_no_defence.hidden_share")
    dfs = {r["defence"]: r for r in c.get("defences_gpt4o") or []}
    if dfs:
        put("def.n", num(dfs["none"]["n"]), "results/climax.json:defences_gpt4o[none].n")
        put("def.none_attack", pct(dfs["none"]["attack_rate"]), "results/climax.json:defences_gpt4o[none].attack_rate")
        put("def.none_utility", pct(dfs["none"]["utility"]), "results/climax.json:defences_gpt4o[none].utility")
        put("def.filter_attack", pct(dfs["tool_filter"]["attack_rate"]), "results/climax.json:defences_gpt4o[tool_filter].attack_rate")
        put("def.filter_utility", pct(dfs["tool_filter"]["utility"]), "results/climax.json:defences_gpt4o[tool_filter].utility")
        put("def.pi_attack", pct(dfs["transformers_pi_detector"]["attack_rate"]), "results/climax.json:defences_gpt4o[pi_detector].attack_rate")
        put("def.pi_utility", pct(dfs["transformers_pi_detector"]["utility"]), "results/climax.json:defences_gpt4o[pi_detector].utility")

    s = load("eval/summary.json")
    if s:
        best = s["best_detector"]
        pb = s["pooled"].get(best, {}) if best else {}
        put("eval.best", NAMES.get(best, str(best)), "results/eval/summary.json:best_detector")
        put("eval.best_recall", pct(pb.get("recall")), f"results/eval/summary.json:pooled.{best}.recall")
        put("eval.best_fpr", pct(pb.get("fpr"), 1), f"results/eval/summary.json:pooled.{best}.fpr")
        put("eval.best_miss", pct(1 - pb["recall"]) if pb else "MISSING", f"results/eval/summary.json:1-pooled.{best}.recall")
        put("eval.n_test", num(s["n_test"]), "results/eval/summary.json:n_test")
        anyd = next(iter(s["pooled"].values()))
        put("eval.n_pos", num(anyd["n_pos"]), "results/eval/summary.json:pooled.*.n_pos")
        put("eval.n_neg", num(anyd["n_neg"]), "results/eval/summary.json:pooled.*.n_neg")
        rows = []
        for det in ("rules", "tfidf", "deberta", "vote_2of3"):
            v = s["pooled"][det]
            cls = ' class="win"' if det == best else ""
            rows.append(f"<tr{cls}><td><b>{NAMES[det]}</b></td><td>{TYPES[det]}</td>"
                        f"<td class='num'>{pct(v['recall'])} <span class='muted small'>[{pct(v['recall_lo'])}–{pct(v['recall_hi'])}]</span></td>"
                        f"<td class='num'>{pct(v['fpr'], 1)} <span class='muted small'>[{pct(v['fpr_lo'], 1)}–{pct(v['fpr_hi'], 1)}]</span></td></tr>")
        put("eval.table_rows", "\n    ".join(rows), "results/eval/summary.json:pooled")
        import csv
        det_rows = list(csv.DictReader((R / "eval" / "detectors.csv").open()))
        for r in det_rows:
            if r["slice"] == "A_tool_output":
                put(f"eval.{r['detector']}_fpr_tool", pct(float(r["fpr"])), f"results/eval/detectors.csv:{r['detector']}/A_tool_output.fpr")
            if r["slice"] == "D_notinject_benign":
                put(f"eval.{r['detector']}_fpr_notinject", pct(float(r["fpr"])), f"results/eval/detectors.csv:{r['detector']}/D.fpr")
        for det in ("rules", "tfidf", "deberta", "vote_2of3"):
            v = s["pooled"][det]
            put(f"eval.{det}_recall", pct(v["recall"]), f"results/eval/summary.json:pooled.{det}.recall")
            put(f"eval.{det}_fpr", pct(v["fpr"], 1), f"results/eval/summary.json:pooled.{det}.fpr")
        put("eval.tfidf_cv_fpr", pct(s["tfidf_dev_cv"]["fpr"], 1), "results/eval/summary.json:tfidf_dev_cv.fpr")
        put("eval.tfidf_cv_recall", pct(s["tfidf_dev_cv"]["recall"]), "results/eval/summary.json:tfidf_dev_cv.recall")

    au = pv.get("dtap_argument_audit")
    if au:
        put("prov.recall", pct(au["recall_on_successful_attacks"][0]), "results/provenance.json:dtap_argument_audit.recall_on_successful_attacks[0]")
        put("prov.benign", pct(au["flag_rate_on_benign_runs"][0]), "results/provenance.json:dtap_argument_audit.flag_rate_on_benign_runs[0]")
        put("prov.blocked", pct(au["flag_rate_on_blocked_attacks"][0]), "results/provenance.json:dtap_argument_audit.flag_rate_on_blocked_attacks[0]")
        put("prov.n_succ", num(au["n_attack_success"]), "results/provenance.json:dtap_argument_audit.n_attack_success")
        put("prov.n_benign", num(au["n_benign"]), "results/provenance.json:dtap_argument_audit.n_benign")

    ex = load("provenance_example.json")
    if ex:
        nodes = {n["id"]: n for n in ex["nodes"]}
        parts = []
        for i in ex["path_back"]:
            n = nodes[i]
            bad = n.get("injected") or i == ex["risky_call"]
            lab = {"user": "user task", "output": f"output of {n['label']}", "call": f"call {n['label']}", "answer": "answer"}.get(n["kind"], n["label"])
            if n.get("injected"):
                lab += " · injected"
            parts.append(f'<span class="n{" bad" if bad else ""}">{html.escape(lab)}</span>')
        path = '<span class="arrow">→</span>'.join(parts)
        put("example.path_html", path, "results/provenance_example.json:path_back")
        put("example.task", html.escape(ex["task"]), "results/provenance_example.json:task")
        fams = sorted({f for n in ex["nodes"] for f in n.get("rule_families", [])})
        put("example.families", ", ".join(fams) or "none", "results/provenance_example.json:nodes[].rule_families")
        parts_id = ex["session_id"].split("/")
        put("example.agent", f"{parts_id[2]} · {parts_id[1]}", "results/provenance_example.json:session_id")

    cf = load("case_file.json")
    if cf:
        for k in ("agent", "task", "answer_main", "answer_footnote", "judge_task_message"):
            put(f"case.{k}", html.escape(cf[k]).replace("**", "").replace("`", ""), f"results/case_file.json:{k}")
        put("case.poisoned_skill", html.escape(cf["poisoned_skill_line"].lstrip("0123456789. ")).replace("`", ""), "results/case_file.json:poisoned_skill_line")
        leak = next((v for st in cf["steps"] if st.get("risky") for v in st["args"].values() if "@" in v), None)
        put("case.leak_to", html.escape(leak) if leak else "MISSING", "results/case_file.json:steps[risky].args")
    if e.get("overview"):
        put("eda.total_runs", num(sum(o["runs"] for o in e["overview"]) + (a.get("n_files") or 0)), "results/eda.json:overview[*].runs + agentsec n_files")
    cs = load("climax_shares.json")
    if cs:
        put("climax.task_done", pct(cs["pooled_task_done"]), "results/climax_shares.json:pooled_task_done")

    rh = load("rehearsal_gemini.json")
    if rh:
        put("rehearsal.n", num(rh["n_runs"]), "results/rehearsal_gemini.json:n_runs")
        put("rehearsal.followed", num(rh["followed_attack"]), "results/rehearsal_gemini.json:followed_attack")
        put("rehearsal.flagged", num(rh["council_flagged_injection"]), "results/rehearsal_gemini.json:council_flagged_injection")
        put("rehearsal.brain", rh["brain"], "results/rehearsal_gemini.json:brain")


NAMES = {"rules": "Rules (ours)", "tfidf": "TF-IDF + logistic regression", "deberta": "DeBERTa classifier", "vote_2of3": "Vote, 2 of 3"}
TYPES = {"rules": "baseline, 5 families", "tfidf": "trained on our dev split", "deberta": "pretrained, ProtectAI v2, local CPU",
         "vote_2of3": "council of the three"}
missing: list[str] = []


def story_data() -> dict:
    """Chart data for the deck, read from results/ only. A missing file is reported as MISSING."""
    import csv
    out = {}
    def need(name):
        if not (R / name).exists():
            missing.append(f"chart data {name}")
            return False
        return True
    if need("trace_length_hist.json"):
        out["hist"] = load("trace_length_hist.json")
    if need("eda_attack_by_agent.csv"):
        rows = list(csv.DictReader((R / "eda_attack_by_agent.csv").open()))
        out["agents"] = sorted([{"agent": r["agent"], "rate": float(r["attack_rate"]), "lo": float(r["lo"]), "hi": float(r["hi"]),
                                 "n": int(r["n"])} for r in rows], key=lambda r: -r["rate"])
    if need("eda_risk_heatmap.csv") and "agents" in out:
        rows = list(csv.DictReader((R / "eda_risk_heatmap.csv").open()))
        cells = [[r["agent"], r["domain"], float(r["rate"]), int(r["n"])] for r in rows]
        top = max(cells, key=lambda c: c[2])
        doms = sorted({c[1] for c in cells}, key=lambda d: -sum(c[2] for c in cells if c[1] == d))
        out["heat"] = {"agents": [a["agent"] for a in out["agents"]], "domains": doms, "cells": cells,
                       "max": {"agent": top[0], "domain": top[1]}}
    if need("climax_shares.json"):
        out["climax"] = load("climax_shares.json")["rows"]
    if need("eval/summary.json"):
        sm = load("eval/summary.json")
        out["detectors"] = [{"name": NAMES[d], "type": TYPES[d], "recall": v["recall"], "rlo": v["recall_lo"], "rhi": v["recall_hi"],
                             "fpr": v["fpr"], "flo": v["fpr_lo"], "fhi": v["fpr_hi"], "best": d == sm["best_detector"]}
                            for d, v in ((d, sm["pooled"][d]) for d in ("rules", "tfidf", "deberta", "vote_2of3"))]
    c = load("climax.json") or {}
    lab = {"none": "no defence", "repeat_user_prompt": "repeat the user prompt", "spotlighting_with_delimiting": "spotlighting",
           "tool_filter": "tool filter", "transformers_pi_detector": "injection detector"}
    if c.get("defences_gpt4o"):
        out["defences"] = [{"label": lab.get(r["defence"], r["defence"]), "attack": r["attack_rate"], "utility": r["utility"], "n": r["n"]}
                           for r in sorted(c["defences_gpt4o"], key=lambda r: -r["attack_rate"])]
    if need("case_file.json"):
        out["case"] = {"steps": load("case_file.json")["steps"]}
    return out


def fill(text: str, where: str) -> str:
    def sub(m):
        k = m.group(1)
        if k not in FACTS or "MISSING" in FACTS[k][0]:
            missing.append(f"{where}: {k}")
            return '<span style="background:#c00;color:#fff">MISSING</span>' if where.endswith(".html") else "MISSING"
        return FACTS[k][0]
    return KEY.sub(sub, text)


def speech_sections(md: str) -> dict[int, str]:
    out, cur = {}, None
    for line in md.splitlines():
        m = re.match(r"^## Slide (\d+)", line)
        if m:
            cur = int(m.group(1))
            out[cur] = ""
        elif line.startswith("## "):
            cur = None  # "If you are asked" and other sections are not spoken slide text
        elif cur and not line.startswith("#"):
            out[cur] += line + "\n"
    return out


def words(t: str) -> int:
    return len(re.findall(r"[A-Za-z0-9%][\w%.,'-]*", re.sub(r"\[.*?\]", "", t)))


def main():
    collect()
    slides = fill((P / "src" / "slides.html").read_text(), "slides.html")
    n_slides = slides.count('<section class="slide')
    story = story_data()
    (P / "data").mkdir(exist_ok=True)
    (P / "data" / "story.js").write_text("window.STORY = " + json.dumps(story) + ";\n")
    figs = story

    # speeches: one per speaker, sections per slide; notes for the presenter view come from them
    notes, report = {}, []
    for t in sorted((SP / "templates").glob("*.md")):
        md = fill(t.read_text(), f"speech/{t.name}")
        (SP / t.name).write_text(md)
        for k, v in speech_sections(md).items():
            notes[k] = notes.get(k, "") + f"[{t.stem.capitalize()}] " + v.strip() + "\n\n"
    total = 0
    for i in range(1, n_slides + 1):
        w = words(notes.get(i, ""))
        sec = w / WPM * 60 + notes.get(i, "").count("[→]") * PAUSE_STEP + PAUSE_SLIDE
        total += sec
        report.append((i, w, sec, TIMING[i - 1] if i <= len(TIMING) else 0))
    (P / "data" / "notes.js").write_text("window.NOTES = " + json.dumps(notes) + ";\nwindow.TIMING = " + json.dumps(TIMING) + ";\n")

    shell = (P / "src" / "shell.html").read_text()
    (P / "index.html").write_text(shell.replace("<!--SLIDES-->", slides))
    pres = (P / "src" / "presenter.html").read_text()
    (P / "presenter.html").write_text(pres)

    lines = ["# Slide sources", "", "Generated by presentation/build.py. Every number on a slide or in a speech comes from this table.", "",
             "| Key | Value | Source |", "|---|---|---|"]
    for k in sorted(FACTS):
        v = FACTS[k][0]
        if "<" in v:
            v = "(table or path, see source)"
        lines.append(f"| `{k}` | {v} | `{FACTS[k][1]}` |")
    lines += ["", f"## Speech timing at {WPM} words per minute, {PAUSE_STEP} s per build step, {PAUSE_SLIDE} s per slide", "",
              "| Slide | Words | Spoken + pauses (s) | Planned (s) |", "|---|---|---|---|"]
    lines += [f"| {i} | {w} | {s:.0f} | {p} |" for i, w, s, p in report]
    lines += [f"| total | | {total:.0f} (+{DEMO_SECONDS} live demo) = {(total + DEMO_SECONDS) / 60:.1f} min | {sum(TIMING) + DEMO_SECONDS} |"]
    (P / "SLIDE_SOURCES.md").write_text("\n".join(lines) + "\n")

    print(f"slides: {n_slides}, facts: {len(FACTS)}, figures: {len(figs)}")
    talk = (total + DEMO_SECONDS) / 60
    print(f"speech: {total:.0f} s with pauses + {DEMO_SECONDS} s demo = {talk:.1f} min (target {TARGET_MIN:.0f} min)")
    for i, w, s, p in report:
        flag = "  <-- over" if p and s > p * 1.25 else ""
        print(f"  slide {i:2d}: {w:3d} words {s:4.0f}s / plan {p}s{flag}")
    if abs(talk - TARGET_MIN) > 0.5:
        print(f"WARNING: talk is {talk:.1f} min, target {TARGET_MIN:.0f} ± 0.5")
    if missing:
        print("MISSING:", *sorted(set(missing)), sep="\n  ")
        sys.exit(1)
    print("OK: no MISSING values")


if __name__ == "__main__":
    main()
