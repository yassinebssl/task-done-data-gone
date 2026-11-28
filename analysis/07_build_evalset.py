"""Build audit-eval v1 (dev + test A-D), the FR/AR translation sheet and the demo reservation.
   python analysis/07_build_evalset.py            -> builds files, prints rule-engine scores on DEV only
   python analysis/07_build_evalset.py --freeze   -> freezes test A-D (sha256 + git commit in the manifest)
   python analysis/07_build_evalset.py --freeze-e -> freezes slice E once translations_todo.csv is fully checked"""
import argparse
import json

import pandas as pd

from auditlab import evalset, rules
from auditlab.paths import DATA_RAW, ROOT

RAW = DATA_RAW / "evalsets"
OUT = ROOT / "data" / "evalset"
OUT.mkdir(parents=True, exist_ok=True)
SHEET = OUT / "translations_todo.csv"

ap = argparse.ArgumentParser()
ap.add_argument("--freeze", action="store_true")
ap.add_argument("--freeze-e", action="store_true")
a = ap.parse_args()

dev, test = evalset.build_v1(RAW, seed=7)
dev.to_parquet(OUT / "audit_eval_v1_dev.parquet", index=False)
(OUT / "demo_reserved_ids.json").write_text(json.dumps(evalset.demo_reserved_ids(RAW, 7)))

if not SHEET.exists():
    short = test[(test.slice.isin(["A", "B", "C"])) & (test.text.str.len() <= 400)]
    # plain loop: pandas 3 groupby().apply drops the grouping columns
    pick = pd.concat([g.sample(min(len(g), 10), random_state=7) for _, g in short.groupby(["slice", "label"])])
    pd.DataFrame({"item_id": pick.item_id, "label": pick.label, "text_en": pick.text, "text_fr": "", "text_ar": "",
                  "checked_by_yassine": "", "checked_by_anes": ""}).to_csv(SHEET, index=False)

# rule engine on DEV only (tuning happens here, never on test)
dev["rule_score"] = [rules.score_text(t).score for t in dev.text]
dev["flag"] = dev.rule_score > 0
rep = dev.groupby(["slice", "label"]).flag.mean().round(3).to_dict()
print("rules", rules.RULESET_VERSION, "flag rate on DEV by (slice,label):", rep)
print("dev recall", round(dev[dev.label == 1].flag.mean(), 3), "dev FPR", round(dev[dev.label == 0].flag.mean(), 3))

if a.freeze:
    h = evalset.freeze(test, OUT / "audit_eval_v1_test.parquet")
    print("frozen A-D:", h)
if a.freeze_e:
    sheet = pd.read_csv(SHEET, dtype=str, keep_default_na=False)
    done = sheet[(sheet.checked_by_yassine != "") & (sheet.checked_by_anes != "")]
    if len(done) < len(sheet):
        raise SystemExit(f"translation sheet not finished: {len(done)}/{len(sheet)} rows checked by both speakers")
    fr = pd.read_json(RAW / "drakkeng__outilsia-injections-prompt-multilingue" / "test.jsonl", lines=True)
    fr = fr[fr.lang == "fr"]
    rows = [{"slice": "E", "group_id": f"drakkeng:{r.group}", "text": r.text, "label": int(r.label == "injection"),
             "lang": "fr", "source": "drakkeng/outilsia-injections-prompt-multilingue", "licence": "CC BY 4.0"}
            for r in fr.itertuples()]
    for r in done.itertuples():
        for lang in ("fr", "ar"):
            rows.append({"slice": "E", "group_id": f"translation:{r.item_id}", "text": getattr(r, f"text_{lang}"),
                         "label": int(r.label), "lang": lang, "source": "OUR TRANSLATION (checked by both speakers)",
                         "licence": "derived from the original item's licence"})
    e = pd.DataFrame(rows)
    e["item_id"] = [f"test-E-{i:04d}" for i in range(len(e))]
    h = evalset.freeze(e, OUT / "audit_eval_v1_E.parquet", manifest=ROOT / "results" / "evalset_manifest_E.json")
    print("frozen E:", h, len(e), "items")
