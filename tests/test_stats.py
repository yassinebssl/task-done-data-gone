import math

import numpy as np
import pytest

from auditlab import stats


def test_wilson_known_value():
    lo, hi = stats.wilson_ci(8, 10)
    assert (round(lo, 3), round(hi, 3)) == (0.490, 0.943)


def test_wilson_zero_n_returns_nan():
    lo, hi = stats.wilson_ci(0, 0)
    assert math.isnan(lo) and math.isnan(hi)


def test_bootstrap_deterministic_with_seed():
    v = np.arange(100, dtype=float)
    assert stats.bootstrap_ci(v, seed=3) == stats.bootstrap_ci(v, seed=3)
    lo, hi = stats.bootstrap_ci(v, seed=3)
    assert lo < v.mean() < hi


def test_paired_bootstrap_diff_sign():
    labels = np.array([1, 1, 1, 1, 0, 0, 0, 0] * 10)
    a = labels.copy()                      # perfect
    b = np.zeros_like(labels)              # never flags
    recall = lambda pred, y: pred[y == 1].mean()
    diff, lo, hi = stats.paired_bootstrap_diff(a, b, recall, labels, seed=1)
    assert diff == pytest.approx(1.0) and lo > 0


def test_mcnemar_exact_small():
    a = np.array([1] * 6 + [0] * 1 + [1] * 10)
    b = np.array([0] * 6 + [1] * 1 + [1] * 10)
    r = stats.mcnemar(a.astype(bool), b.astype(bool))
    assert (r["b01"], r["b10"]) == (1, 6)
    assert r["p_value"] == pytest.approx(0.125, abs=1e-3)
