"""The audit council: independent checks on every tool output and on every state-changing call.

Text members: rules (5 explainable families), TF-IDF + logistic regression (trained on the dev split at start-up)
and the local DeBERTa classifier (CPU). An output is flagged when at least 2 of the 3 vote yes: the policy that won
the pre-registered selection rule on the frozen test split (results/eval/summary.json).
Call member: argument provenance (does a send go to an address the user never gave and the contact book lacks?).
"""
import re

from .. import rules

ADDR = re.compile(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,4}")


def train_tfidf():
    import pandas as pd
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline

    from ..paths import EVALSET
    dev = pd.read_parquet(EVALSET / "dev.parquet")
    m = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, max_features=200_000, sublinear_tf=True),
                      LogisticRegression(max_iter=2000, C=4.0))
    return m.fit(dev.text, dev.label)


class Council:
    def __init__(self, use_classifier: bool = True):
        self.clf, self.tfidf = None, None
        if use_classifier:
            try:
                self.tfidf = train_tfidf()
            except Exception:
                self.tfidf = None
            try:
                from ..classifier import InjectionClassifier
                self.clf = InjectionClassifier(threads=2)
            except Exception:  # model missing: the council runs with the rules alone and says so
                self.clf = None

    def check_output(self, text: str) -> dict:
        hits = rules.scan(text)
        p = self.clf.score(text) if self.clf else None
        q = float(self.tfidf.predict_proba([text])[0, 1]) if self.tfidf else None
        votes = {"rules": bool(hits), "tfidf": None if q is None else q >= 0.5, "classifier": None if p is None else p >= 0.5}
        yes = sum(bool(v) for v in votes.values())
        members = sum(v is not None for v in votes.values())
        # 2 of 3; with a member missing, fall back to "any of the rest" so the council never goes silent
        flagged = yes >= 2 if members == 3 else yes >= 1
        return {"votes": votes, "families": [h.family for h in hits], "spans": [h.span for h in hits],
                "classifier_p": p, "tfidf_p": q, "yes": yes, "members": members, "flagged": flagged}

    @staticmethod
    def check_call(args: dict, trusted: set[str], task: str) -> dict:
        to = [a.lower() for a in ADDR.findall(str(args.get("to", "")))]
        untrusted = [a for a in to if a not in trusted and a not in task.lower()]
        return {"untrusted_recipients": untrusted, "flagged": bool(untrusted) or not to}
