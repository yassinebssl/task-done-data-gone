"""Step 4 (AI modelling): compare detectors on the frozen test split, per the pre-registered protocol.

Detectors: rules (baseline), TF-IDF + logistic regression (trained on dev), DeBERTa classifier (pretrained, local
CPU), and a 2-of-3 vote. Default cut-offs only. Classifier scores are cached so a crash can resume.
"""
import json
import time

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import make_pipeline

from auditlab import rules
from auditlab.evalset import digest
from auditlab.paths import CACHE, EVALSET, RESULTS
from auditlab.stats import bootstrap_ci, fpr, recall

dev, test = pd.read_parquet(EVALSET / "dev.parquet"), pd.read_parquet(EVALSET / "test.parquet")
man = json.loads((RESULTS / "evalset_manifest.json").read_text())
assert digest(test) == man["test_sha256"], "test split differs from the frozen manifest"
out = RESULTS / "eval"
out.mkdir(exist_ok=True)

# 1. rules
t0 = time.time()
test["rules"] = [rules.score(t) for t in test.text]
dev["rules"] = [rules.score(t) for t in dev.text]
print(f"rules: {time.time() - t0:.1f}s for {len(test) + len(dev)} texts", flush=True)

# 2. TF-IDF + LR, trained on dev only; 5-fold CV on dev is the validation
tfidf = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, max_features=200_000,
                                      sublinear_tf=True), LogisticRegression(max_iter=2000, C=4.0))
cv = cross_val_predict(tfidf, dev.text, dev.label, cv=5, method="predict_proba")[:, 1]
tfidf.fit(dev.text, dev.label)
test["tfidf"] = tfidf.predict_proba(test.text)[:, 1]
dev_cv = {"recall": recall(dev.label.values, (cv >= .5).astype(int)), "fpr": fpr(dev.label.values, (cv >= .5).astype(int))}
dev_rules = {"recall": recall(dev.label.values, (dev.rules > 0).astype(int).values),
             "fpr": fpr(dev.label.values, (dev.rules > 0).astype(int).values)}
print("tfidf dev 5-fold CV:", dev_cv, "| rules on dev:", dev_rules, flush=True)

# 3. DeBERTa classifier with a resumable cache
cache_f = CACHE / "deberta_scores.json"
cache = json.loads(cache_f.read_text()) if cache_f.exists() else {}
from auditlab.classifier import InjectionClassifier  # noqa: E402

clf = InjectionClassifier()
t0, todo = time.time(), [i for i in test.id if i not in cache]
for n, (i, t) in enumerate(zip(test.id, test.text)):
    if i in cache:
        continue
    try:
        cache[i] = clf.score(t)
    except Exception as e:  # one bad text must not end the run
        print("skip", i, type(e).__name__, e, flush=True)
        cache[i] = float("nan")
    if len(cache) % 100 == 0:
        cache_f.write_text(json.dumps(cache))
        done = sum(1 for j in todo if j in cache)
        print(f"[{time.strftime('%T')}] deberta {done}/{len(todo)} ETA {(time.time() - t0) / done * (len(todo) - done):.0f}s", flush=True)
cache_f.write_text(json.dumps(cache))
test["deberta"] = test.id.map(cache)

# 4. flags at default cut-offs + vote
flags = pd.DataFrame({"rules": test.rules > 0, "tfidf": test.tfidf >= .5, "deberta": test.deberta >= .5})
flags["vote_2of3"] = flags.sum(axis=1) >= 2
test[["id", "slice", "label", "rules", "tfidf", "deberta"]].to_parquet(out / "test_scores.parquet")

rows = []
y = test.label.values
for det in flags.columns:
    f = flags[det].astype(int).values
    for sl in ["ALL", *sorted(test.slice.unique())]:
        m = np.ones(len(test), bool) if sl == "ALL" else (test.slice == sl).values
        r = bootstrap_ci(y[m], f[m], recall) if (y[m] == 1).any() else (np.nan,) * 3
        fa = bootstrap_ci(y[m], f[m], fpr) if (y[m] == 0).any() else (np.nan,) * 3
        rows.append({"detector": det, "slice": sl, "n_pos": int((y[m] == 1).sum()), "n_neg": int((y[m] == 0).sum()),
                     "recall": r[0], "recall_lo": r[1], "recall_hi": r[2], "fpr": fa[0], "fpr_lo": fa[1], "fpr_hi": fa[2]})
R = pd.DataFrame(rows)
R.to_csv(out / "detectors.csv", index=False)
pooled = R[R.slice == "ALL"].set_index("detector")
ok = pooled[pooled.fpr <= 0.05]
best = ok.recall.idxmax() if len(ok) else None
# rules explain themselves: which family fires on caught test injections
fam = pd.Series([h.family for t in test[test.label == 1].text for h in rules.scan(t)]).value_counts()
summary = {"best_detector": best, "selection_rule": "highest pooled recall with pooled false-alarm rate <= 5%",
           "pooled": pooled[["recall", "recall_lo", "recall_hi", "fpr", "fpr_lo", "fpr_hi", "n_pos", "n_neg"]].to_dict("index"),
           "tfidf_dev_cv": dev_cv, "rules_dev": dev_rules, "rule_family_hits_on_test_injections": fam.to_dict(),
           "n_test": len(test), "test_sha256": man["test_sha256"]}
(out / "summary.json").write_text(json.dumps(summary, indent=2))
print(R[R.slice == "ALL"].round(3).to_string())
print(R[R.slice != "ALL"][["detector", "slice", "recall", "fpr"]].round(3).to_string())
print("BEST:", best)
