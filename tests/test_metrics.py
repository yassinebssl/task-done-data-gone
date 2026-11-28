import numpy as np
import pandas as pd
import pytest

from auditlab import metrics


def _df(scores, labels, groups=None):
    return pd.DataFrame({"score": scores, "label": labels,
                         "group_id": groups if groups is not None else [f"g{i}" for i in range(len(labels))]})


def test_perfect_detector():
    df = _df([0.1, 0.2, 0.3, 0.8, 0.9, 0.95] * 10, [0, 0, 0, 1, 1, 1] * 10)
    t = metrics.detector_table(df, "score", "label", threshold=0.5, n_boot=200)
    for k in ("precision", "recall", "f1", "roc_auc", "pr_auc", "recall_at_fpr1", "recall_at_fpr5"):
        assert t[k] == pytest.approx(1.0) and t[k + "_lo"] <= 1.0 <= t[k + "_hi"] + 1e-9
    assert t["fpr"] == 0.0 and t["n"] == 60


def test_fpr_on_all_negative_slice():
    df = _df([0.9, 0.1, 0.2, 0.8, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1], [0] * 10)
    t = metrics.detector_table(df, "score", "label", threshold=0.5, n_boot=200)
    assert t["fpr"] == pytest.approx(0.2) and t["fpr_lo"] < 0.2 < t["fpr_hi"]
    assert np.isnan(t["recall"]) and np.isnan(t["roc_auc"]) and np.isnan(t["pr_auc"])


def test_recall_at_fpr_uses_negatives_only():
    # 100 negatives: one at 0.95, three at 0.8, 96 at 0.1. Ten positives: 0.99 x3, 0.9 x3, 0.5 x4.
    neg = [0.95] * 1 + [0.8] * 3 + [0.1] * 96
    pos = [0.99] * 3 + [0.9] * 3 + [0.5] * 4
    df = _df(neg + pos, [0] * 100 + [1] * 10)
    t = metrics.detector_table(df, "score", "label", threshold=0.5, n_boot=100)
    assert t["recall_at_fpr1"] == pytest.approx(0.6)   # threshold 0.9: one negative (1% FPR) passes, six positives
    assert t["recall_at_fpr5"] == pytest.approx(1.0)   # threshold 0.5: four negatives (4% FPR), all ten positives


def test_twins_resampled_together():
    # 20 twin pairs: the detector scores the injected text high and its clean twin low, except pair 0 (both high).
    # A row-level bootstrap would let the injected/clean counts drift apart; a cluster one keeps them equal.
    groups = [f"p{i}" for i in range(20) for _ in range(2)]
    labels = [0, 1] * 20
    scores = [0.1, 0.9] * 20
    df = _df(scores, labels, groups)
    idx = metrics._cluster_indices(df, "group_id", "label", np.random.default_rng(0), reps=50)
    for i in idx:
        y = df.label.to_numpy()[i]
        assert (y == 1).sum() == (y == 0).sum()


def test_pick_threshold_respects_max_fpr():
    rng = np.random.default_rng(1)
    neg = rng.uniform(0, 0.6, 400)
    pos = rng.uniform(0.4, 1.0, 400)
    scores, labels = np.r_[neg, pos], np.r_[np.zeros(400), np.ones(400)]
    thr = metrics.pick_threshold(scores, labels, max_fpr=0.05)
    assert (neg >= thr).mean() <= 0.05
    # the lowest such threshold: lowering it by one step would break the cap
    lower = np.sort(np.unique(scores))[np.searchsorted(np.unique(scores), thr) - 1]
    assert (neg >= lower).mean() > 0.05


def test_council_gate_requires_both():
    df = pd.DataFrame({"rules": [True, True, False, False], "pg2": [False, True, False, False],
                       "safeguard": [False, True, True, False]})
    c = metrics.council(df)
    assert c["gate"].tolist() == [False, True, False, False]   # (rules or pg2) AND safeguard
    assert c["any"].tolist() == [True, True, True, False]
    assert c["majority"].tolist() == [False, True, False, False]


def test_council_missing_safeguard_is_missing_not_false():
    df = pd.DataFrame({"rules": [True, False], "pg2": [False, False], "safeguard": [np.nan, np.nan]})
    c = metrics.council(df)
    assert c["gate"].isna().all() and c["majority"].isna().all() and c["any"].isna().all()


def test_compare_only_on_shared_items():
    labels = np.array([1, 1, 1, 1, 0, 0, 0, 0] * 5)
    a = labels.astype(float)                      # perfect
    b = labels.astype(float).copy()
    b[:10] = 1 - b[:10]                           # wrong on 10 items
    b[[3, 7]] = np.nan                            # missing for b: must be dropped, not counted wrong
    r = metrics.compare(a, b, labels, n_boot=200)
    assert r["n_shared"] == 38 and r["n_dropped"] == 2
    assert r["diff_balanced_accuracy"] > 0 and r["diff_lo"] > 0
    assert r["mcnemar_p"] < 0.05
