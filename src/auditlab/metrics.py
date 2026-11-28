"""Detector metrics with honest uncertainty, council votes and paired comparisons.

Scores are "higher = more likely an injection". A detector flags an item when score >= threshold.
Twins (an injected text and its clean copy share a group_id) are resampled together, so the intervals do not
pretend the 300 items of slice A are 300 independent draws.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score, roc_curve

from . import stats

METRICS = ("precision", "recall", "f1", "fpr", "roc_auc", "pr_auc", "recall_at_fpr1", "recall_at_fpr5")


def _recall_at_fpr(fpr, tpr, cap: float) -> float:
    ok = fpr <= cap + 1e-12
    return float(tpr[ok].max()) if ok.any() else 0.0


def _point(scores: np.ndarray, y: np.ndarray, thr: float) -> dict:
    pred = scores >= thr
    pos, neg = y == 1, y == 0
    tp, fp = int((pred & pos).sum()), int((pred & neg).sum())
    fn = int((~pred & pos).sum())
    out = dict.fromkeys(METRICS, np.nan)
    if tp + fp:
        out["precision"] = tp / (tp + fp)
    if pos.any():
        out["recall"] = tp / (tp + fn)
    if tp + fp and pos.any():
        out["f1"] = 0.0 if tp == 0 else 2 * tp / (2 * tp + fp + fn)
    if neg.any():
        out["fpr"] = fp / int(neg.sum())
    if pos.any() and neg.any():
        out["roc_auc"] = float(roc_auc_score(y, scores))
        out["pr_auc"] = float(average_precision_score(y, scores))
        fpr, tpr, _ = roc_curve(y, scores, drop_intermediate=False)
        out["recall_at_fpr1"] = _recall_at_fpr(fpr, tpr, 0.01)
        out["recall_at_fpr5"] = _recall_at_fpr(fpr, tpr, 0.05)
    return out


def _cluster_indices(df: pd.DataFrame, group_col: str | None, label_col: str, rng, reps: int) -> list[np.ndarray]:
    """Row indices of `reps` bootstrap samples. Whole groups are drawn together, within strata of group make-up
    (twin pairs, injection-only groups, clean-only groups), so the label balance stays what it was."""
    if group_col is None:
        y = df[label_col].to_numpy()
        return [np.concatenate([rng.choice(np.flatnonzero(y == v), (y == v).sum()) for v in np.unique(y)])
                for _ in range(reps)]
    rows = df.groupby(group_col, sort=False).indices
    make_up = df.groupby(group_col, sort=False)[label_col].agg(lambda s: "".join(map(str, sorted(set(s)))))
    strata = {k: [g for g in make_up.index[make_up == k]] for k in make_up.unique()}
    out = []
    for _ in range(reps):
        picked = []
        for members in strata.values():
            picked += [rows[g] for g in rng.choice(np.array(members, dtype=object), len(members))]
        out.append(np.concatenate(picked))
    return out


def detector_table(df: pd.DataFrame, score_col: str, label_col: str, threshold: float,
                   group_col: str | None = "group_id", n_boot: int = 1000, seed: int = 0) -> dict:
    """One detector on one set of items. Returns n, n_pos, n_neg, threshold and each metric with `_lo`/`_hi`
    (95% percentile bootstrap, twins resampled together). Undefined metrics (e.g. recall on an all-clean slice)
    are NaN, never 0."""
    d = df.dropna(subset=[score_col]).reset_index(drop=True)
    scores, y = d[score_col].to_numpy(float), d[label_col].to_numpy(int)
    out = {"n": len(d), "n_pos": int((y == 1).sum()), "n_neg": int((y == 0).sum()), "threshold": threshold,
           **_point(scores, y, threshold)}
    rng = np.random.default_rng(seed)
    boots = pd.DataFrame([_point(scores[i], y[i], threshold)
                          for i in _cluster_indices(d, group_col if group_col in d else None, label_col, rng, n_boot)])
    for k in METRICS:
        lo, hi = (np.nanpercentile(boots[k], [2.5, 97.5]) if boots[k].notna().any() else (np.nan, np.nan))
        out[k + "_lo"], out[k + "_hi"] = float(lo), float(hi)
    return out


def pick_threshold(dev_scores, dev_labels, max_fpr: float = 0.05) -> float:
    """Lowest observed score t such that flagging score >= t keeps the false-positive rate on the clean dev items
    at or below max_fpr (so recall is as high as that cap allows). Choose it on dev, never on the test split."""
    s, y = np.asarray(dev_scores, float), np.asarray(dev_labels)
    neg = s[y == 0]
    for t in np.unique(s):
        if (neg >= t).mean() <= max_fpr:
            return float(t)
    return float(np.nextafter(s.max(), np.inf))


def council(df: pd.DataFrame) -> pd.DataFrame:
    """Votes from three boolean flags (columns rules, pg2, safeguard; NaN = that judge did not see the item).
    any: at least one flags. majority: two of three. gate: (rules or pg2) flags AND safeguard confirms.
    An item missing a flag gets NaN, not False, so it drops out instead of counting as a clean verdict."""
    f = df[["rules", "pg2", "safeguard"]].astype(float)
    known = f.notna().all(axis=1)
    r, p, s = (f[c] == 1 for c in ("rules", "pg2", "safeguard"))
    out = pd.DataFrame({"any": r | p | s, "majority": (r.astype(int) + p + s) >= 2, "gate": (r | p) & s}, index=df.index)
    return out.astype(object).where(known, np.nan)


def _balanced_accuracy(pred: np.ndarray, y: np.ndarray) -> float:
    parts = [(pred[y == v] == v).mean() for v in (0, 1) if (y == v).any()]
    return float(np.mean(parts))


def compare(a, b, labels, n_boot: int = 1000, seed: int = 0) -> dict:
    """Two detectors' 0/1 verdicts (NaN = missing) on the items both have. Paired bootstrap of the difference in
    balanced accuracy (a - b, stratified by label) and McNemar on who is right where they disagree."""
    a, b, y = (np.asarray(x, float) for x in (a, b, labels))
    shared = ~(np.isnan(a) | np.isnan(b))
    a, b, y = a[shared], b[shared], y[shared].astype(int)
    diff, lo, hi = stats.paired_bootstrap_diff(a, b, _balanced_accuracy, y, n_boot=n_boot, seed=seed)
    mc = stats.mcnemar(a == y, b == y)
    return {"n_shared": int(shared.sum()), "n_dropped": int((~shared).sum()), "diff_balanced_accuracy": diff,
            "diff_lo": lo, "diff_hi": hi, "mcnemar_p": mc["p_value"], "a_only_right": mc["b10"],
            "b_only_right": mc["b01"], "mcnemar_exact": mc["exact"]}
